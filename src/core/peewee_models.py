from __future__ import annotations

from datetime import datetime, timezone
from typing import ClassVar

from peewee import *

database_proxy = DatabaseProxy()


class BaseModel(Model):
    class Meta:
        database = database_proxy


class Chain(BaseModel):
    id = AutoField()
    name = CharField(max_length=100, unique=True)

    class Meta:
        table_name = "chain"


class Store(BaseModel):
    id = AutoField()
    chain = ForeignKeyField(
        Chain,
        column_name="chain_id",
        on_delete="CASCADE",
        backref="stores",
    )
    name = CharField(max_length=100, unique=True)
    address = CharField(max_length=100, null=True)
    coord_lat = FloatField(
        null=True,
        constraints=[
            Check("coord_lat IS NULL OR coord_lat BETWEEN 0 AND 90")
        ],  # 日本は北半球
    )
    coord_lon = FloatField(
        null=True,
        constraints=[
            Check("coord_lon IS NULL OR coord_lon BETWEEN 0 AND 180")
        ],  # 日本は東半球
    )
    status = TextField(
        default="draft",
        constraints=[Check("status IN ('draft', 'published')")],
    )

    class Meta:
        table_name = "store"
        constraints: ClassVar[list[SQL]] = [
            SQL("CHECK ((coord_lat IS NULL) = (coord_lon IS NULL))"),
        ]


class Plan(BaseModel):
    id = AutoField()
    store = ForeignKeyField(
        Store,
        column_name="store_id",
        on_delete="CASCADE",
        backref="plans",
    )
    plan_kind = TextField(
        constraints=[Check("plan_kind IN ('basic', 'special')")],
    )
    status = TextField(
        default="draft",
        constraints=[Check("status IN ('draft', 'published')")],
    )

    price = IntegerField(constraints=[Check("price >= 0")])
    # 0:00 起点の経過分数（深夜26:00 = 1560 で日跨ぎ比較を単純化）
    recep_start_min = IntegerField(
        null=True,
        constraints=[Check("recep_start_min IS NULL OR recep_start_min >= 0")],
    )
    recep_end_min = IntegerField(
        null=True, constraints=[Check("recep_end_min IS NULL OR recep_end_min >= 0")]
    )
    max_usage_time = IntegerField(
        null=True, constraints=[Check("max_usage_time IS NULL OR max_usage_time > 0")]
    )
    guaranteed_usage_time = IntegerField(
        null=True,
        constraints=[
            Check("guaranteed_usage_time IS NULL OR guaranteed_usage_time > 0")
        ],
    )
    unit_time = IntegerField(
        null=True, constraints=[Check("unit_time IS NULL OR unit_time > 0")]
    )
    free_time = BooleanField(default=False)

    # 区分横断の AND 条件と、矛盾状態を防いだオーダー要件
    members_only = BooleanField(default=False)
    drink_bar_included = BooleanField(
        default=False,
    )
    order_requirement = TextField(
        default="none",
        constraints=[Check("order_requirement IN ('none', 'one_order', 'drink_bar')")],
    )

    note = TextField(null=True)

    updated_at = DateTimeField(
        default=lambda: datetime.now(timezone.utc)
    )  ##上位層でJST変換

    class Meta:
        table_name = "plan"
        indexes = ((("store", "plan_kind", "status"), False),)
        constraints: ClassVar[list[SQL]] = [
            SQL(
                "CHECK (drink_bar_included = 0 OR order_requirement != 'drink_bar')"
            ),  # drink_bar_included=Trueかつorder_requirement='drink_bar'の矛盾をはじく
            SQL(
                "CHECK (recep_start_min IS NULL OR recep_end_min IS NULL OR recep_end_min > recep_start_min)"
            ),  # 受付時間の矛盾チェック
            SQL(
                "CHECK (guaranteed_usage_time IS NULL OR max_usage_time IS NULL OR guaranteed_usage_time <= max_usage_time)"
            ),  # 最低保証時間と最大利用時間の矛盾チェック
        ]


class PlanDayType(BaseModel):  # planと1対多の関係
    plan = ForeignKeyField(
        Plan,
        column_name="plan_id",
        on_delete="CASCADE",
        backref="day_types",
    )
    day_type = TextField(
        constraints=[
            Check(
                "day_type IN ('mon','tue','wed','thu','fri','sat','sun','holiday','before_holiday')"
            )
        ],
    )

    class Meta:
        table_name = "plan_day_type"
        primary_key = CompositeKey("plan", "day_type")
        indexes = ((("day_type", "plan"), False),)


class PlanSpecialDate(BaseModel):  # planと1対多の関係
    plan = ForeignKeyField(
        Plan,
        column_name="plan_id",
        on_delete="CASCADE",
        backref="special_dates",
    )
    date = TextField(
        constraints=[Check("date GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]'")]
    )  # 'YYYY-MM-DD'

    class Meta:
        table_name = "plan_special_date"
        primary_key = CompositeKey("plan", "date")
        indexes = ((("date", "plan"), False),)


class PlanTarget(BaseModel):
    plan = ForeignKeyField(
        Plan,
        column_name="plan_id",
        on_delete="CASCADE",
        backref="targets",
    )
    target_type = TextField(
        constraints=[
            Check("target_type IN ('h_student','u_v_student','adult','over20')")
        ],
    )

    class Meta:
        table_name = "plan_target"
        primary_key = CompositeKey("plan", "target_type")
        indexes = ((("target_type", "plan"), False),)


class Option(BaseModel):
    store = ForeignKeyField(
        Store,
        column_name="store_id",
        on_delete="CASCADE",
        backref="options",
    )
    name = CharField(max_length=50)

    option_type = TextField(
        constraints=[Check("option_type IN ('drink','food','drink_bar')")]
    )

    status = TextField(
        default="draft",
        constraints=[Check("status IN ('draft', 'published')")],
    )

    price = IntegerField(constraints=[Check("price >= 0")])
    # 0:00 起点の経過分数（深夜26:00 = 1560 で日跨ぎ比較を単純化）
    recep_start_min = IntegerField(
        null=True,
        constraints=[Check("recep_start_min IS NULL OR recep_start_min >= 0")],
    )
    recep_end_min = IntegerField(
        null=True,
        constraints=[Check("recep_end_min IS NULL OR recep_end_min >= 0")],
    )

    unit_time = IntegerField(
        null=True, constraints=[Check("unit_time IS NULL OR unit_time > 0")]
    )
    note = TextField(null=True)

    updated_at = DateTimeField(
        default=lambda: datetime.now(timezone.utc)
    )  ##上位層でJST変換

    class Meta:
        table_name = "option"
        constraints: ClassVar[list[SQL]] = [
            SQL(
                "CHECK (recep_start_min IS NULL OR recep_end_min IS NULL OR recep_end_min > recep_start_min)"
            ),  # 受付時間の矛盾チェック
        ]


class OptionTarget(BaseModel):
    option = ForeignKeyField(
        Option,
        column_name="option_id",
        on_delete="CASCADE",
        backref="targets",
    )
    target_type = TextField(
        constraints=[
            Check("target_type IN ('h_student','u_v_student','adult','over20')")
        ],
    )

    class Meta:
        table_name = "option_target"
        primary_key = CompositeKey("option", "target_type")  # 複合主キーで重複を防ぐ
        indexes = ((("target_type", "option"), False),)
