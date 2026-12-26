from __future__ import annotations

from datetime import datetime, timedelta, timezone

from peewee import *

JST = timezone(timedelta(hours=9))
database_proxy = DatabaseProxy()


class BaseModel(Model):
    class Meta:
        database = database_proxy


class Chain(BaseModel):
    name = CharField(max_length=100, unique=True)

    class Meta:
        table_name = "chain"


class Store(BaseModel):
    chain = ForeignKeyField(
        Chain,
        column_name="chain_id",
        on_delete="CASCADE",
        backref="stores",
    )
    name = CharField(max_length=100)
    address = CharField(max_length=100, null=True)
    coord_lat = FloatField(null=True)
    coord_lon = FloatField(null=True)

    class Meta:
        table_name = "store"


class PlanBase(BaseModel):
    price = IntegerField(null=True)  ##一人当たり
    recep_start_time = TextField(null=True)  ##受付開始時刻"00:00"
    recep_end_time = TextField(null=True)  ##受付終了時刻"00:00"
    max_usage_time = IntegerField(null=True)  ##分
    guaranteed_usage_time = IntegerField(null=True)  ##最低保証時間(分)
    free_time = BooleanField(null=True)
    unit_time = IntegerField(null=True)  ##分
    set_drink_bar = BooleanField(null=True)

    h_students = BooleanField(null=True)  ##高校生
    u_v_students = BooleanField(null=True)  ##専門・大学生
    adult = BooleanField(null=True)  ##大人
    members_only = BooleanField(null=True)

    must_order = BooleanField(null=True)
    must_drink_bar = BooleanField(null=True)

    updated_at = DateTimeField(default=lambda: datetime.now(JST))


class BasicPlan(PlanBase):
    store = ForeignKeyField(
        Store,
        column_name="store_id",
        on_delete="CASCADE",
        backref="basic_plans",
    )
    mon_thu = BooleanField(null=True)  ##月-木
    holiday = BooleanField(null=True)
    sunday = BooleanField(null=True)
    saturday = BooleanField(null=True)
    friday = BooleanField(null=True)
    before_holiday = BooleanField(null=True)

    class Meta:
        table_name = "basic_plan"


class SpecialPlan(PlanBase):
    store = ForeignKeyField(
        Store,
        column_name="store_id",
        on_delete="CASCADE",
        backref="special_plans",
    )
    basic_plan = ForeignKeyField(
        BasicPlan,
        column_name="basic_plan_id",
        null=True,
        on_delete="SET NULL",
        backref="special_plans",
    )
    date = TextField(null=True)

    class Meta:
        table_name = "special_plan"


class Option(BaseModel):
    store = ForeignKeyField(
        Store,
        column_name="store_id",
        on_delete="CASCADE",
        backref="options",
    )
    name = CharField(max_length=50, null=True)

    cheapest_drink = BooleanField(null=True)
    cheapest_food = BooleanField(null=True)
    cheapest_drink_bar = BooleanField(null=True)

    price = IntegerField(null=True)
    recep_start_time = TextField(null=True)
    recep_end_time = TextField(null=True)
    unit_time = IntegerField(null=True)

    updated_at = DateTimeField(default=lambda: datetime.now(JST))

    class Meta:
        table_name = "option"
