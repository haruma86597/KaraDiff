from dataclasses import dataclass
from datetime import datetime


# 専用のセンチネル値
class _UnsetType:
    pass


UNSET = _UnsetType()


# --- Chain ---


@dataclass(frozen=True)
class ChainDTO:
    id: int
    name: str


@dataclass(frozen=True)
class ChainCreateDTO:
    name: str


@dataclass(frozen=True)
class ChainUpdateDTO:
    name: str | _UnsetType = UNSET


# --- Store ---


@dataclass(frozen=True)
class StoreDTO:
    id: int
    chain_id: int
    name: str
    address: str | None
    coord_lat: float | None
    coord_lon: float | None


@dataclass(frozen=True)
class StoreCreateDTO:
    chain_id: int
    name: str
    address: str | None = None
    coord_lat: float | None = None
    coord_lon: float | None = None


@dataclass(frozen=True)
class StoreUpdateDTO:
    chain_id: int | _UnsetType = UNSET
    name: str | _UnsetType = UNSET
    address: str | None | _UnsetType = UNSET
    coord_lat: float | None | _UnsetType = UNSET
    coord_lon: float | None | _UnsetType = UNSET


# --- PlanBase (継承用基底 DTO) ---


@dataclass(frozen=True, kw_only=True)
class PlanBaseDTO:
    price: int | None
    recep_start_time: str | None
    recep_end_time: str | None
    max_usage_time: int | None
    guaranteed_usage_time: int | None
    free_time: bool | None
    unit_time: int | None
    set_drink_bar: bool | None
    h_students: bool | None
    u_v_students: bool | None
    adult: bool | None
    members_only: bool | None
    must_order: bool | None
    must_drink_bar: bool | None
    updated_at: datetime


@dataclass(frozen=True, kw_only=True)
class PlanBaseCreateDTO:
    price: int | None = None
    recep_start_time: str | None = None
    recep_end_time: str | None = None
    max_usage_time: int | None = None
    guaranteed_usage_time: int | None = None
    free_time: bool | None = None
    unit_time: int | None = None
    set_drink_bar: bool | None = None
    h_students: bool | None = None
    u_v_students: bool | None = None
    adult: bool | None = None
    members_only: bool | None = None
    must_order: bool | None = None
    must_drink_bar: bool | None = None


@dataclass(frozen=True, kw_only=True)
class PlanBaseUpdateDTO:
    price: int | None | _UnsetType = UNSET
    recep_start_time: str | None | _UnsetType = UNSET
    recep_end_time: str | None | _UnsetType = UNSET
    max_usage_time: int | None | _UnsetType = UNSET
    guaranteed_usage_time: int | None | _UnsetType = UNSET
    free_time: bool | None | _UnsetType = UNSET
    unit_time: int | None | _UnsetType = UNSET
    set_drink_bar: bool | None | _UnsetType = UNSET
    h_students: bool | None | _UnsetType = UNSET
    u_v_students: bool | None | _UnsetType = UNSET
    adult: bool | None | _UnsetType = UNSET
    members_only: bool | None | _UnsetType = UNSET
    must_order: bool | None | _UnsetType = UNSET
    must_drink_bar: bool | None | _UnsetType = UNSET


# --- BasicPlan ---


@dataclass(frozen=True, kw_only=True)
class BasicPlanDTO(PlanBaseDTO):
    id: int
    store_id: int
    mon_thu: bool | None
    holiday: bool | None
    sunday: bool | None
    saturday: bool | None
    friday: bool | None
    before_holiday: bool | None


@dataclass(frozen=True, kw_only=True)
class BasicPlanCreateDTO(PlanBaseCreateDTO):
    store_id: int
    mon_thu: bool | None = None
    holiday: bool | None = None
    sunday: bool | None = None
    saturday: bool | None = None
    friday: bool | None = None
    before_holiday: bool | None = None


@dataclass(frozen=True, kw_only=True)
class BasicPlanUpdateDTO(PlanBaseUpdateDTO):
    store_id: int | _UnsetType = UNSET
    mon_thu: bool | None | _UnsetType = UNSET
    holiday: bool | None | _UnsetType = UNSET
    sunday: bool | None | _UnsetType = UNSET
    saturday: bool | None | _UnsetType = UNSET
    friday: bool | None | _UnsetType = UNSET
    before_holiday: bool | None | _UnsetType = UNSET


# --- SpecialPlan ---


@dataclass(frozen=True, kw_only=True)
class SpecialPlanDTO(PlanBaseDTO):
    id: int
    store_id: int
    basic_plan_id: int | None
    date: str | None


@dataclass(frozen=True, kw_only=True)
class SpecialPlanCreateDTO(PlanBaseCreateDTO):
    store_id: int
    basic_plan_id: int | None = None
    date: str | None = None


@dataclass(frozen=True, kw_only=True)
class SpecialPlanUpdateDTO(PlanBaseUpdateDTO):
    store_id: int | _UnsetType = UNSET
    basic_plan_id: int | None | _UnsetType = UNSET
    date: str | None | _UnsetType = UNSET


# --- Option ---


@dataclass(frozen=True)
class OptionDTO:
    id: int
    store_id: int
    name: str | None
    cheapest_drink: bool | None
    cheapest_food: bool | None
    cheapest_drink_bar: bool | None
    price: int | None
    recep_start_time: str | None
    recep_end_time: str | None
    unit_time: int | None
    updated_at: datetime


@dataclass(frozen=True)
class OptionCreateDTO:
    store_id: int
    name: str | None = None
    cheapest_drink: bool | None = None
    cheapest_food: bool | None = None
    cheapest_drink_bar: bool | None = None
    price: int | None = None
    recep_start_time: str | None = None
    recep_end_time: str | None = None
    unit_time: int | None = None


@dataclass(frozen=True)
class OptionUpdateDTO:
    store_id: int | _UnsetType = UNSET
    name: str | None | _UnsetType = UNSET
    cheapest_drink: bool | None | _UnsetType = UNSET
    cheapest_food: bool | None | _UnsetType = UNSET
    cheapest_drink_bar: bool | None | _UnsetType = UNSET
    price: int | None | _UnsetType = UNSET
    recep_start_time: str | None | _UnsetType = UNSET
    recep_end_time: str | None | _UnsetType = UNSET
    unit_time: int | None | _UnsetType = UNSET
