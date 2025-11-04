from typing import List
import uuid
import os

from modules.base_transform import BaseTransform
from models import Username, ProfileURL
from parsers import parse_sherlock
from config import SHERLOCK_PATH

class SherlockTransform(BaseTransform):
    transform_name = "Sherlock"
    input_entity = Username

    async def run(self) -> List[ProfileURL]:
        # Sherlock writes JSON output to a file, so we create a temporary one.
        temp_file = f"/tmp/{self.input_entity.value}_{uuid.uuid4()}.json"

        command = [
            "python3",
            SHERLOCK_PATH,
            "--json", temp_file,
            self.input_entity.value
        ]

        await self._run_subprocess(command)

        # Read the output from the temporary file
        try:
            with open(temp_file, 'r') as f:
                output = f.read()
            # Clean up the temporary file
            os.remove(temp_file)
        except FileNotFoundError:
            # If the file wasn't created, it means no profiles were found
            # or an error occurred, which _run_subprocess would have printed.
            output = "{}"

        return self.parse(output)

    def parse(self, output: str) -> List[ProfileURL]:
        return parse_sherlock(output)
