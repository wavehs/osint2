from typing import List, Union

from modules.base_transform import BaseTransform
from models import Subdomain, TechnologyData, NmapResult
from parsers import parse_whatweb, parse_nmap

class WhatWebTransform(BaseTransform):
    transform_name = "WhatWeb"
    input_entity = Subdomain

    async def run(self) -> List[TechnologyData]:
        command = [
            "whatweb",
            f"--log-json=-", # Output JSON to stdout
            self.input_entity.value
        ]
        stdout, _ = await self._run_subprocess(command)
        return self.parse(stdout)

    def parse(self, output: str) -> List[TechnologyData]:
        return parse_whatweb(output)

class SubdomainNmapTransform(BaseTransform):
    transform_name = "Nmap (Subdomain)"
    input_entity = Subdomain

    async def run(self) -> List[Union[NmapResult, IPAddress]]:
        # Nmap is run against the domain, which will resolve to an IP.
        # The parser will extract the IP from the Nmap output.
        command = [
            "nmap",
            "-sV", # Version detection
            "-oX", "-", # XML output to stdout
            "--top-ports", "100",
            self.input_entity.value
        ]
        stdout, _ = await self._run_subprocess(command)
        return self.parse(stdout)

    def parse(self, output: str) -> List[Union[NmapResult, IPAddress]]:
        nmap_result = parse_nmap(output)
        results = [nmap_result]
        if nmap_result.ip_address:
            results.append(IPAddress(value=nmap_result.ip_address))
        return results
