from abc import ABC, abstractmethod
from typing import List
import asyncio
from models import Entity

class BaseTransform(ABC):
    """
    Abstract Base Class for all transforms. It defines the "contract"
    that every transform must follow. The engine interacts with transforms
    through this interface.
    """

    # The user-friendly name of the transform
    transform_name: str = "Base"
    # The type of Pydantic Entity this transform accepts as input
    input_entity: Entity = Entity

    def __init__(self, input_entity: Entity):
        """
        Initializes the transform with the input entity.

        :param input_entity: An instance of a Pydantic Entity model.
        """
        if not isinstance(input_entity, self.input_entity):
            raise TypeError(
                f"Input entity for {self.transform_name} must be of type "
                f"{self.input_entity.__name__}, but got "
                f"{type(input_entity).__name__}."
            )
        self.input_entity = input_entity

    @abstractmethod
    async def run(self) -> List[Entity]:
        """
        The main method to execute the transform's logic. This must be
        implemented by all subclasses.

        It should execute the external tool, parse its output, and return
        a list of new Pydantic Entity objects.

        :return: A list of Pydantic Entity objects.
        """
        pass

    async def _run_subprocess(self, command: list) -> (str, str):
        """
        A helper method to run an external command asynchronously and safely.

        :param command: A list of strings representing the command and its arguments.
        :return: A tuple containing stdout and stderr as strings.
        """
        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()

            if process.returncode != 0:
                print(f"Error in {self.transform_name}: {stderr.decode(errors='ignore')}")
                # Optionally, you could raise an exception here
                # raise RuntimeError(f"Subprocess error: {stderr.decode(errors='ignore')}")

            return stdout.decode(errors='ignore'), stderr.decode(errors='ignore')

        except FileNotFoundError:
            print(f"Error: The command '{command[0]}' was not found.")
            # This often means the tool is not installed or not in the system's PATH.
            return "", f"Command not found: {command[0]}"
        except Exception as e:
            print(f"An unexpected error occurred while running {self.transform_name}: {e}")
            return "", str(e)

    @abstractmethod
    def parse(self, output: str) -> List[Entity]:
        """
        Parses the raw output from the subprocess.
        This must be implemented by all subclasses.
        """
        pass
