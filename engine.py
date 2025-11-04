import asyncio
from typing import Dict, List, Type

from sqlalchemy.orm import sessionmaker

from database import Entity as DBEntity, EntityStatus, SessionLocal, Transform, TransformResult
from models import Domain, Subdomain, IPAddress, Username, Entity as PydanticEntity
from modules.base_transform import BaseTransform
from modules.domain_transforms import Sublist3rTransform, TheHarvesterTransform, DnsReconTransform
from modules.subdomain_transforms import WhatWebTransform, SubdomainNmapTransform
from modules.ip_transforms import NmapTransform
from modules.username_transforms import SherlockTransform
from config import MAX_CONCURRENT_TRANSFORMS

class InvestigationEngine:
    def __init__(self, session: sessionmaker):
        self.session = session
        self.db = self.session()
        self.semaphore = asyncio.Semaphore(MAX_CONCURRENT_TRANSFORMS)
        self.transform_map = self._get_transform_map()

    def _get_transform_map(self) -> Dict[Type[PydanticEntity], List[Type[BaseTransform]]]:
        """
        This is the "brain" of the engine. It maps Pydantic entity types
        to the list of transforms that can be run on them.
        """
        return {
            Domain: [Sublist3rTransform, TheHarvesterTransform, DnsReconTransform],
            Subdomain: [WhatWebTransform, SubdomainNmapTransform],
            IPAddress: [NmapTransform],
            Username: [SherlockTransform],
        }

    async def run_investigation(self, initial_entity: PydanticEntity):
        """Starts and manages the investigation process."""
        print(f"Starting investigation for: {initial_entity.value}")
        self._add_entity_to_db(initial_entity)

        await self._main_loop()

    async def _main_loop(self):
        """
        The "heart" of the engine. It continuously fetches entities
        from the database and runs transforms on them.
        """
        try:
            while True:
                entity_to_process = self._get_next_entity()
                if not entity_to_process:
                    print("No more entities to process. Investigation complete.")
                    break

                await self._process_entity(entity_to_process)
        finally:
            self.db.close()

    def _get_next_entity(self) -> DBEntity | None:
        """Retrieves the next entity in QUEUED status from the DB."""
        next_entity = self.db.query(DBEntity).filter(DBEntity.status == EntityStatus.QUEUED).first()
        if next_entity:
            next_entity.status = EntityStatus.PROCESSING
            self.db.commit()
            self.db.refresh(next_entity)
            return next_entity
        return None

    async def _process_entity(self, db_entity: DBEntity):
        """Processes a single entity by running all applicable transforms."""
        print(f"Processing {db_entity.type}: {db_entity.value}")
        pydantic_entity = self._db_to_pydantic(db_entity)

        if type(pydantic_entity) in self.transform_map:
            tasks = []
            for transform_class in self.transform_map[type(pydantic_entity)]:
                transform_instance = transform_class(pydantic_entity)
                tasks.append(self._run_transform(transform_instance, db_entity.id))

            await asyncio.gather(*tasks)

        self._update_entity_status(db_entity.id, EntityStatus.DONE)

    async def _run_transform(self, transform: BaseTransform, source_entity_id: int):
        """Runs a single transform and saves the results."""
        async with self.semaphore:
            try:
                print(f"Running transform {transform.transform_name} on {transform.input_entity.value}...")
                results = await transform.run()

                if not isinstance(results, list):
                    results = [results]

                for result in results:
                    if isinstance(result, PydanticEntity):
                        self._add_entity_to_db(result, source_entity_id, transform.transform_name)
                    else:
                        print(f"  [{transform.transform_name}] Found data: {result}")

            except Exception as e:
                print(f"Error running transform {transform.transform_name}: {e}")
                self._update_entity_status(source_entity_id, EntityStatus.ERROR)

    def _add_entity_to_db(self, entity: PydanticEntity, source_id: int = None, transform_name: str = None):
        """Adds a new entity to the database and creates the transform result link."""
        existing_entity = self.db.query(DBEntity).filter_by(value=entity.value).first()
        if not existing_entity:
            new_db_entity = DBEntity(
                type=entity.__class__.__name__,
                value=entity.value,
                status=EntityStatus.QUEUED
            )
            self.db.add(new_db_entity)
            self.db.commit()
            self.db.refresh(new_db_entity)
            print(f"  [+] Discovered new {new_db_entity.type}: {new_db_entity.value}")
            new_entity_id = new_db_entity.id
        else:
            new_entity_id = existing_entity.id

        if source_id and transform_name:
            transform_db = self._get_or_create_transform(transform_name)
            new_result = TransformResult(
                source_entity_id=source_id,
                transform_id=transform_db.id,
                new_entity_id=new_entity_id
            )
            self.db.add(new_result)
            self.db.commit()

    def _get_or_create_transform(self, transform_name: str) -> Transform:
        """Gets a transform from the DB or creates it if it doesn't exist."""
        transform_db = self.db.query(Transform).filter_by(name=transform_name).first()
        if not transform_db:
            transform_db = Transform(name=transform_name)
            self.db.add(transform_db)
            self.db.commit()
            self.db.refresh(transform_db)
        return transform_db

    def _update_entity_status(self, entity_id: int, status: EntityStatus):
        """Updates the status of an entity in the database."""
        entity = self.db.query(DBEntity).filter_by(id=entity_id).one()
        entity.status = status
        self.db.commit()

    def _db_to_pydantic(self, db_entity: DBEntity) -> PydanticEntity | None:
        """Converts a SQLAlchemy Entity to a Pydantic Entity."""
        entity_map = {
            "Domain": Domain,
            "Subdomain": Subdomain,
            "IPAddress": IPAddress,
            "Username": Username,
        }
        if db_entity.type in entity_map:
            return entity_map[db_entity.type](value=db_entity.value)
        return None
