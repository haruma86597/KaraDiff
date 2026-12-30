from core.peewee_models import *
from core.schemas import *

# region --- 書き込み---
# chainテーブルはスクリプトから書き込まない


def sync_store(db: SqliteDatabase, new_store_data: list[StoreCreate]):
    """入力データに同期する なければ作成、変更があれば更新、削除されていたら削除 storeは親テーブルだから削除からインサートができない"""
    # 差分判定に使うユニークキー タプル
    judge_keys = set()
    with db.atomic():  # 途中で失敗したら全てロールバックさせる
        for data in new_store_data:
            judge_keys.add(data.name)

            # 1. 既存なら取得、なければ作成（get_or_create）
            record, created = Store.get_or_create(  # (モデルインスタンス, 真偽値)
                name=data.name,  # 検索条件
                defaults=data.model_dump(),
            )

            # 2. 既存だった場合、値が変わっていればUPDATE
            if not created:
                for key, value in data.model_dump().items():
                    setattr(record, key, value)
                record.save()

        # 3. 既存DBにあるが、最新データ（incoming_keys）に含まれないものを削除
        existing_records = Store.select(Store.id, Store.name)  # 取得
        ids_to_delete = [
            r.id for r in existing_records if (r.name) not in judge_keys
        ]  # 含まれないものを確認

        if ids_to_delete:
            # ここで本当に消えたプランだけが削除される（子テーブルも道連れになる）
            Store.delete().where(Store.id.in_(ids_to_delete)).execute()


def replace_plan(
    db: SqliteDatabase,
    store_id: PositiveInt,
    new_plan_data: list[BasicPlanCreate | SpecialPlanCreate],
):
    if not new_plan_data:
        raise ValueError("空データでのリプレイス操作はできません")

    with db.atomic():
        Plan.delete().where(Plan.store == store_id).execute()
        for data in new_plan_data:
            plan = Plan.create(
                **data.model_dump(exclude={"targets", "day_types", "special_dates"})
            )

            for target in data.targets:
                PlanTarget.create(plan_id=plan.id, target_type=target)

            if isinstance(data, BasicPlanCreate):
                for day_type in data.day_types:
                    PlanDayType.create(plan_id=plan.id, day_type=day_type)
            elif isinstance(data, SpecialPlanCreate):
                for date in data.special_dates:
                    PlanSpecialDate.create(plan_id=plan.id, date=date)


def replace_option(
    db: SqliteDatabase,
    store_id: PositiveInt,
    new_option_data: list[OptionCreate],
):
    if not new_option_data:
        raise ValueError("空データでのリプレイス操作はできません")

    with db.atomic():
        Option.delete().where(Option.store == store_id).execute()

        for data in new_option_data:
            option = Option.create(**data.model_dump(exclude={"targets"}))

            for target in data.targets:
                OptionTarget.create(option_id=option.id, target_type=target)


# endregion

# region ---読み込み---


# endregion
