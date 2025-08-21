from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
import json

@dataclass
class Experience:
    company: str = ""
    role: str = ""
    start: str = ""
    end: str = ""
    desc: str = ""

@dataclass
class Education:
    institution: str = ""
    degree: str = ""
    start: str = ""
    end: str = ""
    desc: str = ""

@dataclass
class ResumeData:
    name: str = ""
    title: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""
    summary: str = ""
    skills: List[str] = field(default_factory=list)
    projects: List[str] = field(default_factory=list)
    experience: List[Experience] = field(default_factory=list)
    education: List[Education] = field(default_factory=list)
    photo_path: Optional[str] = None

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)

    @staticmethod
    def from_json(s: str) -> "ResumeData":
        d = json.loads(s)
        exp = [Experience(**e) for e in d.get("experience", [])]
        edu = [Education(**e) for e in d.get("education", [])]
        return ResumeData(
            name=d.get("name",""),
            title=d.get("title",""),
            email=d.get("email",""),
            phone=d.get("phone",""),
            address=d.get("address",""),
            summary=d.get("summary",""),
            skills=d.get("skills",[]),
            projects=d.get("projects",[]),
            experience=exp,
            education=edu,
            photo_path=d.get("photo_path")
        )
