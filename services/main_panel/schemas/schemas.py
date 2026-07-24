from pydantic import BaseModel, SecretStr, Field, ConfigDict
from typing import Annotated
from uuid import UUID

class LogIn(BaseModel):
    login: Annotated[str, Field(min_length=4, max_length=100, strict= True, 
                                title= "Users Login", description="Uniqe user login",
                                pattern=r"^[a-zA-Z]+$")]
    password: Annotated[SecretStr, Field(min_length=5, max_length=50,
                                        title="Users passwors",
                                        description="Unique user password",)]


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    unic_id: Annotated[UUID, Field(description="Users UUID in our platform", strict=True, title= "UUID User")]
    name: Annotated[str, Field(max_length=50,
                               min_length=2,strict=True,
                                title="User name",
                                description="User name",
                                pattern=r"^[a-zA-Z]+$" )]
    departament: Annotated[str, Field(max_length=100,
                               min_length=2,strict=True,
                                title="User departament",
                                description="User departament",
                                pattern=r"^[a-zA-Z_]+$" )]
    role: Annotated[str, Field(max_length=50,
                               min_length=2,strict=True,
                                title="User role",
                                description="User role",
                                pattern=r"^(admin|manager|worker)$")]
    tg_id: Annotated[str | None, Field(default= None, min_length=1, max_length=50, strict= True, 
                                title= "Users TG ID", description="Uniqe telegramm ID")]
    login: Annotated[str, Field(min_length=4, max_length=100, strict= True, 
                                title= "Users Login", description="Uniqe user login",
                                pattern=r"^[a-zA-Z]+$")]


class CreateUser(BaseModel):
    name: Annotated[str, Field(max_length=50,
                               min_length=2,strict=True,
                                title="User name",
                                description="User name",
                                pattern=r"^[a-zA-Z]+$" )]
    departament: Annotated[str, Field(max_length=100,
                               min_length=2,strict=True,
                                title="User departament",
                                description="User departament",
                                pattern=r"^[a-zA-Z_]+$" )]
    role: Annotated[str, Field(max_length=50,
                               min_length=2,strict=True,
                                title="User role",
                                description="User role",
                                pattern=r"^(admin|manager|worker)$",)]
    tg_id: Annotated[str | None, Field(default= None, min_length=1, max_length=50, strict= True, 
                                title= "Users TG ID", description="Uniqe user telegramm ID")]
    login: Annotated[str, Field(min_length=4, max_length=100, strict= True, 
                                title= "Users Login", description="Uniqe user login",
                                pattern=r"^[a-zA-Z]+$")]
    
    password: Annotated[SecretStr, Field(min_length=5, max_length=50,
                                        title="Users passwors",
                                        description="Unique user password",
                                        )]
    
class UpdateUser(BaseModel):
    departament: Annotated[str | None, Field(default=None,
                                             min_length=2,
                                             max_length=100,
                                             pattern=r"^[a-zA-Z_]+$")] = None
    role: Annotated[str | None, Field(default=None,
                                      min_length=2,
                                      max_length=50,
                                      pattern=r"^(admin|manager|worker)$")] = None
    tg_id: Annotated[str | None, Field(default=None,
                                       min_length=1,
                                       max_length=50)] = None
    password: Annotated[SecretStr | None, Field(default=None,
                                                min_length=5,
                                                max_length=50,)] = None


class TelegramBindIn(BaseModel):
    unic_id: UUID
    tg_id: Annotated[str, Field(min_length=1, max_length=50)]

class TelegramLinkOut(BaseModel):
    bot_url: str
    unic_id: UUID
