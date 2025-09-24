from pydantic import BaseModel
from typing import Optional

class Step(BaseModel):
    StepNumber: int
    Task: str

class MaintenanceTasks(BaseModel):
    MaintenanceTaskType: str
    MaintenanceTaskName: str
    NumSteps: int
    Steps: list[Step]

class InfoSection(BaseModel):
    SectionNumber: int
    SectionHeading: str
    SectionDetails: list[str]
    
class ChapterLevel(BaseModel):
    ChapterNumber: int
    ChapterName: str
    ChapterIntroduction: str
    InfoSections: Optional[list[InfoSection]]
    MaintenanceTasks: Optional[list[MaintenanceTasks]]

class FileLevel(BaseModel):
    Chapters: list[ChapterLevel]

