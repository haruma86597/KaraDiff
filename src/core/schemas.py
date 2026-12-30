from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationInfo,
    field_validator,
    model_validator,
)

# SQLite の CHECK 制約と同じ許容値を1箇所にまとめる
Status = Literal["draft", "published"]
OrderRequirement = Literal["none", "one_order", "drink_bar"]
DayType = Literal[
    "mon", "tue", "wed", "thu", "fri", "sat", "sun", "holiday", "before_holiday"
]
TargetType = Literal["h_student", "u_v_student", "adult", "over20"]
OptionType = Literal["drink", "food", "drink_bar"]

NonNegativeInt = Annotated[int, Field(ge=0)]  # 0以上の整数
PositiveInt = Annotated[int, Field(gt=0)]  # 1以上の整数

# --- Base ---


class InputModel(BaseModel):
    # タイプミスした余計なキーを黙って捨てずにエラーにする
    model_config = ConfigDict(extra="forbid")


class ReadModel(BaseModel):
    # 読み込み時の設定
    model_config = ConfigDict(frozen=True, from_attributes=True)


# --- Chain ---


class ChainCreate(InputModel):
    name: str = Field(min_length=1, max_length=100)


class ChainUpdate(InputModel):
    name: str = Field(min_length=1, max_length=100)


class ChainRead(ReadModel):
    id: int
    name: str


# region --- Store ---


class StoreCreate(InputModel):
    chain_id: PositiveInt
    name: str = Field(min_length=1, max_length=100)
    address: str | None = Field(default=None, max_length=100)
    coord_lat: float | None = Field(default=None, ge=0, le=90)
    coord_lon: float | None = Field(default=None, ge=0, le=180)
    status: Status = "draft"

    @model_validator(mode="after")
    def check_coords_pair(self) -> Self:
        if (self.coord_lat is None) != (self.coord_lon is None):
            raise ValueError(
                "coord_lat と coord_lon は両方指定するか両方 None にしてください"
            )
        return self


class StoreUpdate(InputModel):
    chain_id: PositiveInt | None = None
    name: str | None = Field(default=None, min_length=1, max_length=100)
    address: str | None = Field(default=None, max_length=100)
    coord_lat: float | None = Field(default=None, ge=0, le=90)
    coord_lon: float | None = Field(default=None, ge=0, le=180)
    status: Status | None = None

    # 型チェックの前に指定フィールドに処理する
    @field_validator("chain_id", "name", "status", mode="before")
    @classmethod
    # 明示的なNone代入を弾く
    def reject_explicit_none(cls, value: object, info: ValidationInfo) -> object:
        if value is None:
            raise ValueError(f"{info.field_name} に None は指定できません")
        return value


class StoreRead(ReadModel):
    id: int
    chain_id: int
    name: str
    address: str | None
    coord_lat: float | None
    coord_lon: float | None
    status: Status


# endregion

# region --- Plan---
# planとその子テーブルを集約して一つのモデルにまとめる設計


class _PlanCreateBase(InputModel):
    store_id: PositiveInt
    status: Status = "draft"
    price: NonNegativeInt
    recep_start_min: NonNegativeInt | None = None
    recep_end_min: NonNegativeInt | None = None
    max_usage_time: PositiveInt | None = None
    guaranteed_usage_time: PositiveInt | None = None
    unit_time: PositiveInt | None = None
    free_time: bool = False
    members_only: bool = False
    drink_bar_included: bool = False
    order_requirement: OrderRequirement = "none"
    note: str | None = None
    # set にすることで重複指定（例: ["adult", "adult"]）を自動吸収し、複合PKと揃える
    targets: set[TargetType] = Field(
        min_length=1
    )  # targetsはプランに一つ以上ある必要があるから

    @model_validator(mode="after")
    def check_plan_rules(self) -> Self:
        if self.drink_bar_included and self.order_requirement == "drink_bar":
            raise ValueError("ドリンクバー込みプランに drink_bar 必須は指定できません")
        if (
            self.recep_start_min is not None
            and self.recep_end_min is not None
            and self.recep_end_min <= self.recep_start_min
        ):
            raise ValueError("recep_end_min は recep_start_min より後にしてください")
        if (
            self.guaranteed_usage_time is not None
            and self.max_usage_time is not None
            and self.guaranteed_usage_time > self.max_usage_time
        ):
            raise ValueError(
                "guaranteed_usage_time は max_usage_time 以下にしてください"
            )
        return self


class BasicPlanCreate(_PlanCreateBase):
    plan_kind: Literal["basic"] = "basic"
    day_types: set[DayType] = Field(min_length=1)


class SpecialPlanCreate(_PlanCreateBase):
    plan_kind: Literal["special"] = "special"
    special_dates: set[date] = Field(min_length=1)


# 生dict/JSONから判別するときは TypeAdapter(PlanCreate).validate_python(data) を使う
PlanCreate = Annotated[
    BasicPlanCreate | SpecialPlanCreate,
    Field(discriminator="plan_kind"),
]


class PlanUpdate(InputModel):
    # plan_kind の変更は許可しない
    status: Status | None = None
    price: NonNegativeInt | None = None
    recep_start_min: NonNegativeInt | None = None
    recep_end_min: NonNegativeInt | None = None
    max_usage_time: PositiveInt | None = None
    guaranteed_usage_time: PositiveInt | None = None
    unit_time: PositiveInt | None = None
    free_time: bool | None = None
    members_only: bool | None = None
    drink_bar_included: bool | None = None
    order_requirement: OrderRequirement | None = None
    note: str | None = None
    # 指定された場合だけ子テーブルを全置換する（未指定なら既存維持）
    targets: set[TargetType] | None = Field(default=None, min_length=1)
    day_types: set[DayType] | None = Field(default=None, min_length=1)
    special_dates: set[date] | None = Field(default=None, min_length=1)

    @field_validator(
        "status",
        "price",
        "free_time",
        "members_only",
        "drink_bar_included",
        "order_requirement",
        "targets",
        "day_types",
        "special_dates",
        mode="before",
    )
    @classmethod
    def reject_explicit_none(cls, value: object, info: ValidationInfo) -> object:
        if value is None:
            raise ValueError(f"{info.field_name} に None は指定できません")
        return value

    @model_validator(mode="after")
    def check_exclusive_children(self) -> Self:
        if self.day_types is not None and self.special_dates is not None:
            raise ValueError("day_types と special_dates は同時に更新できません")
        return self


class PlanRead(ReadModel):
    id: int
    store_id: int
    plan_kind: Literal["basic", "special"]
    status: Status
    price: int
    recep_start_min: int | None
    recep_end_min: int | None
    max_usage_time: int | None
    guaranteed_usage_time: int | None
    unit_time: int | None
    free_time: bool
    members_only: bool
    drink_bar_included: bool
    order_requirement: OrderRequirement
    note: str | None
    targets: frozenset[TargetType]
    day_types: frozenset[DayType] = frozenset()
    special_dates: frozenset[date] = frozenset()
    updated_at: datetime


# endregion


# --- Option ---


class OptionCreate(InputModel):
    store_id: PositiveInt
    name: str | None = Field(default=None, min_length=1, max_length=50)
    option_type: OptionType
    status: Status = "draft"
    price: NonNegativeInt
    recep_start_min: NonNegativeInt | None = None
    recep_end_min: NonNegativeInt | None = None
    unit_time: PositiveInt | None = None
    note: str | None = None
    targets: set[TargetType] = Field(mini_length=1)

    @model_validator(mode="after")
    def check_recep_range(self) -> Self:
        if (
            self.recep_start_min is not None
            and self.recep_end_min is not None
            and self.recep_end_min <= self.recep_start_min
        ):
            raise ValueError("recep_end_min は recep_start_min より後にしてください")
        return self


class OptionUpdate(InputModel):
    # PlanUpdate と方針を揃え、store_id の付け替えは禁止
    name: str | None = Field(default=None, min_length=1, max_length=50)
    option_type: OptionType | None = None
    status: Status | None = None
    price: NonNegativeInt | None = None
    recep_start_min: NonNegativeInt | None = None
    recep_end_min: NonNegativeInt | None = None
    unit_time: PositiveInt | None = None
    note: str | None = None
    # 指定された場合だけ子テーブルを全置換する（未指定なら既存維持）
    targets: set[TargetType] | None = Field(default=None, min_length=1)

    # DB で NOT NULL の列だけ明示的な None を拒否（nullable 列は None クリアを許可）
    @field_validator("option_type", "status", "price", "targets", mode="before")
    @classmethod
    def reject_explicit_none(cls, value: object, info: ValidationInfo) -> object:
        if value is None:
            raise ValueError(f"{info.field_name} に None は指定できません")
        return value

    @model_validator(mode="after")
    def check_recep_range(self) -> Self:
        if (
            self.recep_start_min is not None
            and self.recep_end_min is not None
            and self.recep_end_min <= self.recep_start_min
        ):
            raise ValueError("recep_end_min は recep_start_min より後にしてください")
        return self


class OptionRead(ReadModel):
    id: int
    store_id: int
    name: str | None
    option_type: OptionType
    status: Status
    price: int
    recep_start_min: int | None
    recep_end_min: int | None
    unit_time: int | None
    note: str | None
    targets: frozenset[TargetType]
    updated_at: datetime
