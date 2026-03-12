# Pydantic is a Python library used to define structured data models with validation.
# Basically does type and error checking automatically
from pydantic import BaseModel, Field

'''
This file is basically the shape of the input to ChemFlow.

Before ChemFlow can run anything, it needs to know:
- what run is being requested
- how it should be executed
- whether syncing is enabled

config.py defines that structure in code.

Per-job config such as:
run name
command
workdir
docker image
execution mode
'''

# This is the most important section, because it defines the actual job
class RunConfig(BaseModel):
    name: str
    command: str
    workdir: str = "."

# Tells chemflow how to run the job, as it needs to know which execution path to take.
class ExecConfig(BaseModel):
    mode: str = "local"

# Tells chemflow whether it should sync results to remote storage. 
# Syncing is optional behavior, so it belongs in its own config section.
class SyncConfig(BaseModel):
    enabled: bool = False

# Containerizer run description
class DockerConfig(BaseModel):
    enabled: bool = False
    image: str | None = None
    container_workdir: str = "/workspace"

# This is the full config object, which can be later accessed cleanly
class ChemFlowJobConfig(BaseModel):
    run: RunConfig
    exec: ExecConfig
    docker: DockerConfig = Field(default_factory=DockerConfig)
    sync: SyncConfig = Field(default_factory=SyncConfig)


