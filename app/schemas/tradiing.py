from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.db.models.trading import OrderStatus, ProposalStatus, TradeAction


# --- Companies ---
class CompanyBase(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=200)
    rank: int | None = Field(default=None, ge=1)
    valuation_usd: Decimal | None = Field(default=None, ge=0)
    sector: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=100)
    exchange: str | None = Field(default=None, max_length=50)
    is_active: bool = True


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    rank: int | None = Field(default=None, ge=1)
    valuation_usd: Decimal | None = Field(default=None, ge=0)
    sector: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=100)
    exchange: str | None = Field(default=None, max_length=50)
    is_active: bool | None = None


class CompanyRead(CompanyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    updated_at: datetime


# --- Allocations ---
class AllocationBase(BaseModel):
    company_id: int
    allocated_amount_usd: Decimal = Field(..., gt=0)
    allowed_risk_threshold: Decimal = Field(..., gt=0, le=100)
    is_active: bool = True


class AllocationCreate(AllocationBase):
    pass


class AllocationUpdate(BaseModel):
    allocated_amount_usd: Decimal | None = Field(default=None, gt=0)
    allowed_risk_threshold: Decimal | None = Field(default=None, gt=0, le=100)
    is_active: bool | None = None


class AllocationRead(AllocationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    company: CompanyRead | None = None


# --- Trade Proposals ---
class TradeProposalBase(BaseModel):
    allocation_id: int
    action: TradeAction
    amount_usd: Decimal = Field(..., gt=0)
    predicted_price_usd: Decimal | None = Field(default=None, gt=0)
    confidence_score: Decimal | None = Field(default=None, ge=0, le=1)
    estimated_gain_usd: Decimal | None = None
    estimated_gain_pct: Decimal | None = None
    rationale: str | None = None
    agent_metadata: dict[str, Any] | None = None


class TradeProposalCreate(TradeProposalBase):
    pass


class TradeProposalDecision(BaseModel):
    """Payload used when the user approves or rejects a proposal."""

    approved: bool


class TradeProposalRead(TradeProposalBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: ProposalStatus
    created_at: datetime
    decided_at: datetime | None = None


# --- Orders ---
class OrderBase(BaseModel):
    proposal_id: int | None = None
    broker_order_id: str | None = None
    ticker: str = Field(..., min_length=1, max_length=20)
    side: TradeAction
    amount_usd: Decimal = Field(..., gt=0)
    filled_qty: Decimal | None = Field(default=None, ge=0)
    filled_avg_price: Decimal | None = Field(default=None, gt=0)
    status: OrderStatus = OrderStatus.SUBMITTED


class OrderCreate(OrderBase):
    pass


class OrderRead(OrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    executed_at: datetime