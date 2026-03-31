from typing import Optional, Any
from pydantic import BaseModel


class JiraProject(BaseModel):
    id: str
    key: str
    name: str


class JiraUser(BaseModel):
    accountId: Optional[str] = None
    displayName: Optional[str] = None
    name: Optional[str] = None


class JiraIssueType(BaseModel):
    name: str
    iconUrl: Optional[str] = None


class JiraStatus(BaseModel):
    name: str
    statusCategory: Optional[dict] = None


class JiraField(BaseModel):
    name: Optional[str] = None
    value: Optional[str] = None


class JiraIssueFields(BaseModel):
    summary: Optional[str] = None
    issuetype: Optional[JiraIssueType] = None
    status: Optional[JiraStatus] = None
    assignee: Optional[JiraUser] = None
    reporter: Optional[JiraUser] = None
    created: Optional[str] = None
    updated: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[JiraField] = None
    labels: list[str] = []
    components: list[JiraField] = []
    fixVersions: list[JiraField] = []
    customfield_10204: Optional[JiraField] = None
    timeoriginalestimate: Optional[int] = None
    timespent: Optional[int] = None
    remainingestimate: Optional[int] = None


class JiraIssue(BaseModel):
    id: str
    key: str
    fields: JiraIssueFields


class SavedQuery(BaseModel):
    name: str
    description: Optional[str] = None
    jql: str
