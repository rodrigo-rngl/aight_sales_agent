from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base declarativa central para todos os modelos do banco."""


class CompanySegment(Enum):
    COMERCIO = "Comércio"
    EDUCACAO = "Educação"
    SAUDE_E_BEM_ESTAR = "Saúde e Bem-estar"
    TECNOLOGIA_DA_INFORMACAO = "Tecnologia da Informação (TI)"
    MARKETING_E_PUBLICIDADE = "Marketing e Publicidade"
    SERVICOS_JURIDICOS = "Serviços Jurídicos"
    SERVICOS_CONTABEIS = "Serviços Contábeis"
    SERVICOS_IMOBILIARIOS = "Serviços Imobiliários"
    ENTRETERIMENTO_E_CULTURA = "Entreterimento e Cultura"
    AUDIOVISUAL = "Audiovisual"
    OUTROS = "Outros"


class MonthlyRevenueRange(Enum):
    UNKNOWN = "Não sei responder."
    WITHOUT_REVENUE = "Sem rendimento no momento."
    UP_TO_6K = "Até R$6 mil"
    FROM_6K_TO_30K = "De R$6 mil a R$30 mil."
    ABOVE_30K = "Mais de R$30 mil."


class ConversationStatus(Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class CurrentStageSalesFunnel(Enum):
    NEW_CUSTOMER = 'NEW_CUSTOMER'
    CUSTOMER_QUALIFICATION = 'CUSTOMER_QUALIFICATION'
    SUBMISSION_OF_PROPOSAL = 'SUBMISSION_OF_PROPOSAL'
    CUSTOMER_WON = 'CUSTOMER_WON'
    CUSTOMER_LOST = 'CUSTOMER_LOST'


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    segment: Mapped[CompanySegment] = mapped_column(
        SAEnum(CompanySegment, name="company_segment_enum"),
        nullable=False
    )
    number_employees: Mapped[int] = mapped_column(Integer, nullable=False)
    monthly_revenue_range: Mapped[MonthlyRevenueRange] = mapped_column(
        SAEnum(MonthlyRevenueRange, name="monthly_revenue_range_enum"),
        nullable=False
    )
    about_description: Mapped[str] = mapped_column(Text, nullable=False)

    customer: Mapped[Customer] = relationship(
        back_populates="company", uselist=False
    )


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT"),
        unique=True,
        nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True)
    company_position: Mapped[str] = mapped_column(String(120), nullable=False)

    company: Mapped[Company] = relationship(
        back_populates="customer")
    conversations: Mapped[list["Conversation"]] = relationship(
        back_populates="customer",
        cascade="all, delete-orphan"
    )


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(
        String, primary_key=True)
    customer_id: Mapped[UUID] = mapped_column(
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False
    )
    status: Mapped[ConversationStatus] = mapped_column(
        SAEnum(ConversationStatus, name="conversation_status_enum"),
        nullable=False,
        default=ConversationStatus.OPEN
    )
    current_stage_sales_funnel: Mapped[CurrentStageSalesFunnel] = mapped_column(
        SAEnum(CurrentStageSalesFunnel, name="current_stage_sales_funnel_enum"),
        nullable=False,
        default=CurrentStageSalesFunnel.NEW_CUSTOMER
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    customer: Mapped[Customer] = relationship(back_populates="conversations")
