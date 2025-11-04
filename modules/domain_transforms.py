from typing import List, Union
import uuid

from modules.base_transform import BaseTransform
from models import Domain, Subdomain, Email, IPAddress, DNSRecordData
from parsers import parse_sublist3r, parse_theharvester, parse_dnsrecon
from config import SUBLIST3R_PATH, DNSRECON_PATH
import os

class Sublist3rTransform(BaseTransform):
    transform_name = "Sublist3r"
    input_entity = Domain

    async def run(self) -> List[Subdomain]:
        command = [
            "python3",
            SUBLIST3R_PATH,
            "-d", self.input_entity.value,
            "-n" # No color
        ]
        stdout, _ = await self._run_subprocess(command)
        return self.parse(stdout)

    def parse(self, output: str) -> List[Subdomain]:
        return parse_sublist3r(output)

class TheHarvesterTransform(BaseTransform):
    transform_name = "theHarvester"
    input_entity = Domain

    async def run(self) -> List[Union[Subdomain, Email, IPAddress]]:
        # theHarvester requires a temporary file for its JSON output
        temp_file = f"/tmp/{uuid.uuid4()}.json"
        command = [
            "theHarvester",
            "-d", self.input_entity.value,
            "-b", "all",
            "-f", temp_file
        ]

        await self._run_subprocess(command)

        # Read and parse the output file
        try:
            with open(temp_file, 'r') as f:
                output = f.read()
            # Clean up the temporary file
            os.remove(temp_file)
        except FileNotFoundError:
            output = "{}" # Return empty JSON if file not found

        return self.parse(output)

    def parse(self, output: str) -> List[Union[Subdomain, Email, IPAddress]]:
        parsed_data = parse_theharvester(output)
        entities = []
        entities.extend(parsed_data.get("subdomains", []))
        entities.extend(parsed_data.get("emails", []))
        entities.extend(parsed_data.get("ip_addresses", []))
        return entities

class DnsReconTransform(BaseTransform):
    transform_name = "DnsRecon"
    input_entity = Domain

    async def run(self) -> List[DNSRecordData]:
        command = [
            "python3",
            DNSRECON_PATH,
            "-d", self.input_entity.value,
            "-t", "std",
            "--json", "-" # Output JSON to stdout
        ]
        stdout, _ = await self._run_subprocess(command)
        return self.parse(stdout)

    def parse(self, output: str) -> List[DNSRecordData]:
        return parse_dnsrecon(output)
