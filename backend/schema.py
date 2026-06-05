from typing import List

import sqlalchemy.dialects.mysql
from sqlalchemy import ForeignKey, String, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class PhishingType(Base):
    __tablename__ = "phishing_types"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(30), nullable=False)

    email_templates: Mapped[List["EmailTemplate"]] = relationship(
        back_populates="phishing_type", cascade="all, delete-orphan"
    )

class UserTarget(Base):
    __tablename__ = "user_targets"

    id: Mapped[int] = mapped_column(primary_key=True)

    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    email_address: Mapped[str] = mapped_column(String(30), nullable=False)

    attacks: Mapped[List["Attack"]] = relationship(
        back_populates="user_target", cascade="all, delete-orphan"
    )

class EmailTemplate(Base):
    __tablename__ = "email_templates"

    id: Mapped[int] = mapped_column(primary_key=True)
    phishing_type_id = mapped_column(ForeignKey("phishing_types.id"))

    subject_template: Mapped[str] = mapped_column(sqlalchemy.dialects.mysql.TEXT, nullable=False)
    body_template: Mapped[str] = mapped_column(sqlalchemy.dialects.mysql.TEXT, nullable=False)

    phishing_type: Mapped["PhishingType"] = relationship(back_populates="email_templates")
    attacks: Mapped[List["Attack"]] = relationship(back_populates="email_template")

class Attack(Base):
    __tablename__ = "attacks"

    id: Mapped[int] = mapped_column(primary_key=True)
    email_template_id = mapped_column(ForeignKey("email_templates.id"))
    user_target_id = mapped_column(ForeignKey("user_targets.id"))

    link_redirect_url: Mapped[str] = mapped_column(sqlalchemy.dialects.mysql.TEXT)
    sent: Mapped[bool] = mapped_column(Boolean, default=False) 
    successful: Mapped[bool] = mapped_column(Boolean, default=False) 

    email_template: Mapped["EmailTemplate"] = relationship(back_populates="attacks")
    user_target: Mapped["UserTarget"] = relationship(back_populates="attacks")