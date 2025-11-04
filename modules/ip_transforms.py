from modules.base_transform import BaseTransform
from models import IPAddress, NmapResult
from parsers import parse_nmap

class NmapTransform(BaseTransform):
    transform_name = "Nmap (IP)"
    input_entity = IPAddress

    async def run(self) -> NmapResult:
        command = [
            "nmap",
            "-sV", # Version detection
            "-oX", "-", # XML output to stdout
            "--top-ports", "100",
            self.input_entity.value
        ]
        stdout, _ = await self._run_subprocess(command)
        return self.parse(stdout)

    def parse(self, output: str) -> NmapResult:
        return parse_nmap(output)
