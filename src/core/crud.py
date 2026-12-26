from datetime import datetime

from core.database import ALL_MODELS, RecordNotFoundError, database, handle_db_errors
from core.peewee_models import *
from core.schemas import *


def init_db() -> None:
    with database.connection_context():
        database.create_tables(ALL_MODELS, safe=True)


class StoreCRUD:
    @staticmethod
    def _to_dto(model: Store) -> StoreDTO:
        """ModelからDTOへの変換"""
        return StoreDTO(
            id=model.id,
            chain_id=model.chain_id,
            name=model.name,
            address=model.address,
            coord_lat=model.coord_lat,
            coord_lon=model.coord_lon,
        )

    @handle_db_errors("create store")
    def create(self, payload: StoreCreateDTO) -> StoreDTO:
        with database.atomic():
            store = Store.create(
                chain_id=payload.chain_id,
                name=payload.name,
                address=payload.address,
                coord_lat=payload.coord_lat,
                coord_lon=payload.coord_lon,
            )
        return self._to_dto(store)

    @handle_db_errors("read_all store")
    def read_all(self, limit: int = 50, offset: int = 0) -> list[StoreDTO]:
        query = Store.select().order_by(Store.id.asc()).limit(limit).offset(offset)
        return [self._to_dto(u) for u in query]

    @handle_db_errors("read_by_id store")
    def read_by_id(self, id: int) -> StoreDTO | None:
        store = Store.get_or_none(Store.id == id)
        return self._to_dto(store) if store else None

    @handle_db_errors("update store")
    def update(self, id: int, payload: StoreUpdateDTO) -> StoreDTO:
        update_fields = {}
        if payload.chain_id is not UNSET:
            update_fields[Store.chain] = payload.chain_id
        if payload.name is not UNSET:
            update_fields[Store.name] = payload.name
        if payload.address is not UNSET:
            update_fields[Store.address] = payload.address
        if payload.coord_lat is not UNSET:
            update_fields[Store.coord_lat] = payload.coord_lat
        if payload.coord_lon is not UNSET:
            update_fields[Store.coord_lon] = payload.coord_lon

        if not update_fields:
            store = self.read_by_id(id)
            if not store:
                raise RecordNotFoundError(f"Store not found: {id}")
            return self._to_dto(store)

        with database.atomic():
            # Read-Modify-Writeを避け、単一のUPDATE文でアトミックに更新
            rows_updated = Store.update(update_fields).where(Store.id == id).execute()
            if rows_updated == 0:
                raise RecordNotFoundError(f"Store not found: {id}")
            # 更新後の最新状態を取得してDTOで返す
            updated_store = Store.get_by_id(id)
        return self._to_dto(updated_store)

    @handle_db_errors("delete store")
    def delete(self, id: int) -> None:
        with database.atomic():
            rows_deleted = Store.delete().where(Store.id == id).execute()
            if rows_deleted == 0:
                raise RecordNotFoundError(f"Store not found: {id}")


class BasicPlanCRUD:
    @staticmethod
    def _to_dto(model: BasicPlan) -> BasicPlanDTO:
        """ModelからDTOへの変換"""
        return BasicPlanDTO(
            id=model.id,
            store_id=model.store_id,
            price=model.price,
            recep_start_time=model.recep_start_time,
            recep_end_time=model.recep_end_time,
            max_usage_time=model.max_usage_time,
            guaranteed_usage_time=model.guaranteed_usage_time,
            free_time=model.free_time,
            unit_time=model.unit_time,
            set_drink_bar=model.set_drink_bar,
            h_students=model.h_students,
            u_v_students=model.u_v_students,
            adult=model.adult,
            members_only=model.members_only,
            must_order=model.must_order,
            must_drink_bar=model.must_drink_bar,
            mon_thu=model.mon_thu,
            holiday=model.holiday,
            sunday=model.sunday,
            saturday=model.saturday,
            friday=model.friday,
            before_holiday=model.before_holiday,
            updated_at=model.updated_at,
        )

    @handle_db_errors("create basic_plan")
    def create(self, payload: BasicPlanCreateDTO) -> BasicPlanDTO:
        with database.atomic():
            plan = BasicPlan.create(
                store_id=payload.store_id,
                price=payload.price,
                recep_start_time=payload.recep_start_time,
                recep_end_time=payload.recep_end_time,
                max_usage_time=payload.max_usage_time,
                guaranteed_usage_time=payload.guaranteed_usage_time,
                free_time=payload.free_time,
                unit_time=payload.unit_time,
                set_drink_bar=payload.set_drink_bar,
                h_students=payload.h_students,
                u_v_students=payload.u_v_students,
                adult=payload.adult,
                members_only=payload.members_only,
                must_order=payload.must_order,
                must_drink_bar=payload.must_drink_bar,
                mon_thu=payload.mon_thu,
                holiday=payload.holiday,
                sunday=payload.sunday,
                saturday=payload.saturday,
                friday=payload.friday,
                before_holiday=payload.before_holiday,
            )
        return self._to_dto(plan)

    @handle_db_errors("read_all basic_plan")
    def read_all(self, limit: int = 50, offset: int = 0) -> list[BasicPlanDTO]:
        query = (
            BasicPlan.select().order_by(BasicPlan.id.asc()).limit(limit).offset(offset)
        )
        return [self._to_dto(p) for p in query]

    @handle_db_errors("read_by_id basic_plan")
    def read_by_id(self, id: int) -> BasicPlanDTO | None:
        plan = BasicPlan.get_or_none(BasicPlan.id == id)
        return self._to_dto(plan) if plan else None

    @handle_db_errors("update basic_plan")
    def update(self, id: int, payload: BasicPlanUpdateDTO) -> BasicPlanDTO:
        update_fields = {}
        if payload.store_id is not UNSET:
            update_fields[BasicPlan.store] = payload.store_id
        if payload.price is not UNSET:
            update_fields[BasicPlan.price] = payload.price
        if payload.recep_start_time is not UNSET:
            update_fields[BasicPlan.recep_start_time] = payload.recep_start_time
        if payload.recep_end_time is not UNSET:
            update_fields[BasicPlan.recep_end_time] = payload.recep_end_time
        if payload.max_usage_time is not UNSET:
            update_fields[BasicPlan.max_usage_time] = payload.max_usage_time
        if payload.guaranteed_usage_time is not UNSET:
            update_fields[BasicPlan.guaranteed_usage_time] = (
                payload.guaranteed_usage_time
            )
        if payload.free_time is not UNSET:
            update_fields[BasicPlan.free_time] = payload.free_time
        if payload.unit_time is not UNSET:
            update_fields[BasicPlan.unit_time] = payload.unit_time
        if payload.set_drink_bar is not UNSET:
            update_fields[BasicPlan.set_drink_bar] = payload.set_drink_bar
        if payload.h_students is not UNSET:
            update_fields[BasicPlan.h_students] = payload.h_students
        if payload.u_v_students is not UNSET:
            update_fields[BasicPlan.u_v_students] = payload.u_v_students
        if payload.adult is not UNSET:
            update_fields[BasicPlan.adult] = payload.adult
        if payload.members_only is not UNSET:
            update_fields[BasicPlan.members_only] = payload.members_only
        if payload.must_order is not UNSET:
            update_fields[BasicPlan.must_order] = payload.must_order
        if payload.must_drink_bar is not UNSET:
            update_fields[BasicPlan.must_drink_bar] = payload.must_drink_bar
        if payload.mon_thu is not UNSET:
            update_fields[BasicPlan.mon_thu] = payload.mon_thu
        if payload.holiday is not UNSET:
            update_fields[BasicPlan.holiday] = payload.holiday
        if payload.sunday is not UNSET:
            update_fields[BasicPlan.sunday] = payload.sunday
        if payload.saturday is not UNSET:
            update_fields[BasicPlan.saturday] = payload.saturday
        if payload.friday is not UNSET:
            update_fields[BasicPlan.friday] = payload.friday
        if payload.before_holiday is not UNSET:
            update_fields[BasicPlan.before_holiday] = payload.before_holiday

        if not update_fields:
            plan = self.read_by_id(id)
            if not plan:
                raise RecordNotFoundError(f"BasicPlan not found: {id}")
            return plan

        update_fields[BasicPlan.updated_at] = datetime.now(JST)

        with database.atomic():
            rows_updated = (
                BasicPlan.update(update_fields).where(BasicPlan.id == id).execute()
            )
            if rows_updated == 0:
                raise RecordNotFoundError(f"BasicPlan not found: {id}")
            updated_plan = BasicPlan.get_by_id(id)
        return self._to_dto(updated_plan)

    @handle_db_errors("delete basic_plan")
    def delete(self, id: int) -> None:
        with database.atomic():
            rows_deleted = BasicPlan.delete().where(BasicPlan.id == id).execute()
            if rows_deleted == 0:
                raise RecordNotFoundError(f"BasicPlan not found: {id}")


class SpecialPlanCRUD:
    @staticmethod
    def _to_dto(model: SpecialPlan) -> SpecialPlanDTO:
        """ModelからDTOへの変換"""
        return SpecialPlanDTO(
            id=model.id,
            store_id=model.store_id,
            basic_plan_id=model.basic_plan_id,
            date=model.date,
            price=model.price,
            recep_start_time=model.recep_start_time,
            recep_end_time=model.recep_end_time,
            max_usage_time=model.max_usage_time,
            guaranteed_usage_time=model.guaranteed_usage_time,
            free_time=model.free_time,
            unit_time=model.unit_time,
            set_drink_bar=model.set_drink_bar,
            h_students=model.h_students,
            u_v_students=model.u_v_students,
            adult=model.adult,
            members_only=model.members_only,
            must_order=model.must_order,
            must_drink_bar=model.must_drink_bar,
            updated_at=model.updated_at,
        )

    @handle_db_errors("create special_plan")
    def create(self, payload: SpecialPlanCreateDTO) -> SpecialPlanDTO:
        with database.atomic():
            plan = SpecialPlan.create(
                store_id=payload.store_id,
                basic_plan_id=payload.basic_plan_id,
                date=payload.date,
                price=payload.price,
                recep_start_time=payload.recep_start_time,
                recep_end_time=payload.recep_end_time,
                max_usage_time=payload.max_usage_time,
                guaranteed_usage_time=payload.guaranteed_usage_time,
                free_time=payload.free_time,
                unit_time=payload.unit_time,
                set_drink_bar=payload.set_drink_bar,
                h_students=payload.h_students,
                u_v_students=payload.u_v_students,
                adult=payload.adult,
                members_only=payload.members_only,
                must_order=payload.must_order,
                must_drink_bar=payload.must_drink_bar,
            )
        return self._to_dto(plan)

    @handle_db_errors("read_all special_plan")
    def read_all(self, limit: int = 50, offset: int = 0) -> list[SpecialPlanDTO]:
        query = (
            SpecialPlan.select()
            .order_by(SpecialPlan.id.asc())
            .limit(limit)
            .offset(offset)
        )
        return [self._to_dto(p) for p in query]

    @handle_db_errors("read_by_id special_plan")
    def read_by_id(self, id: int) -> SpecialPlanDTO | None:
        plan = SpecialPlan.get_or_none(SpecialPlan.id == id)
        return self._to_dto(plan) if plan else None

    @handle_db_errors("update special_plan")
    def update(self, id: int, payload: SpecialPlanUpdateDTO) -> SpecialPlanDTO:
        update_fields = {}
        if payload.store_id is not UNSET:
            update_fields[SpecialPlan.store] = payload.store_id
        if payload.basic_plan_id is not UNSET:
            update_fields[SpecialPlan.basic_plan] = payload.basic_plan_id
        if payload.date is not UNSET:
            update_fields[SpecialPlan.date] = payload.date
        if payload.price is not UNSET:
            update_fields[SpecialPlan.price] = payload.price
        if payload.recep_start_time is not UNSET:
            update_fields[SpecialPlan.recep_start_time] = payload.recep_start_time
        if payload.recep_end_time is not UNSET:
            update_fields[SpecialPlan.recep_end_time] = payload.recep_end_time
        if payload.max_usage_time is not UNSET:
            update_fields[SpecialPlan.max_usage_time] = payload.max_usage_time
        if payload.guaranteed_usage_time is not UNSET:
            update_fields[SpecialPlan.guaranteed_usage_time] = (
                payload.guaranteed_usage_time
            )
        if payload.free_time is not UNSET:
            update_fields[SpecialPlan.free_time] = payload.free_time
        if payload.unit_time is not UNSET:
            update_fields[SpecialPlan.unit_time] = payload.unit_time
        if payload.set_drink_bar is not UNSET:
            update_fields[SpecialPlan.set_drink_bar] = payload.set_drink_bar
        if payload.h_students is not UNSET:
            update_fields[SpecialPlan.h_students] = payload.h_students
        if payload.u_v_students is not UNSET:
            update_fields[SpecialPlan.u_v_students] = payload.u_v_students
        if payload.adult is not UNSET:
            update_fields[SpecialPlan.adult] = payload.adult
        if payload.members_only is not UNSET:
            update_fields[SpecialPlan.members_only] = payload.members_only
        if payload.must_order is not UNSET:
            update_fields[SpecialPlan.must_order] = payload.must_order
        if payload.must_drink_bar is not UNSET:
            update_fields[SpecialPlan.must_drink_bar] = payload.must_drink_bar

        if not update_fields:
            plan = self.read_by_id(id)
            if not plan:
                raise RecordNotFoundError(f"SpecialPlan not found: {id}")
            return plan

        update_fields[SpecialPlan.updated_at] = datetime.now(JST)

        with database.atomic():
            rows_updated = (
                SpecialPlan.update(update_fields).where(SpecialPlan.id == id).execute()
            )
            if rows_updated == 0:
                raise RecordNotFoundError(f"SpecialPlan not found: {id}")
            updated_plan = SpecialPlan.get_by_id(id)
        return self._to_dto(updated_plan)

    @handle_db_errors("delete special_plan")
    def delete(self, id: int) -> None:
        with database.atomic():
            rows_deleted = SpecialPlan.delete().where(SpecialPlan.id == id).execute()
            if rows_deleted == 0:
                raise RecordNotFoundError(f"SpecialPlan not found: {id}")


class OptionCRUD:
    @staticmethod
    def _to_dto(model: Option) -> OptionDTO:
        """ModelからDTOへの変換"""
        return OptionDTO(
            id=model.id,
            store_id=model.store_id,
            name=model.name,
            cheapest_drink=model.cheapest_drink,
            cheapest_food=model.cheapest_food,
            cheapest_drink_bar=model.cheapest_drink_bar,
            price=model.price,
            recep_start_time=model.recep_start_time,
            recep_end_time=model.recep_end_time,
            unit_time=model.unit_time,
            updated_at=model.updated_at,
        )

    @handle_db_errors("create option")
    def create(self, payload: OptionCreateDTO) -> OptionDTO:
        with database.atomic():
            option = Option.create(
                store_id=payload.store_id,
                name=payload.name,
                cheapest_drink=payload.cheapest_drink,
                cheapest_food=payload.cheapest_food,
                cheapest_drink_bar=payload.cheapest_drink_bar,
                price=payload.price,
                recep_start_time=payload.recep_start_time,
                recep_end_time=payload.recep_end_time,
                unit_time=payload.unit_time,
            )
        return self._to_dto(option)

    @handle_db_errors("read_all option")
    def read_all(self, limit: int = 50, offset: int = 0) -> list[OptionDTO]:
        query = Option.select().order_by(Option.id.asc()).limit(limit).offset(offset)
        return [self._to_dto(o) for o in query]

    @handle_db_errors("read_by_id option")
    def read_by_id(self, id: int) -> OptionDTO | None:
        option = Option.get_or_none(Option.id == id)
        return self._to_dto(option) if option else None

    @handle_db_errors("update option")
    def update(self, id: int, payload: OptionUpdateDTO) -> OptionDTO:
        update_fields = {}
        if payload.store_id is not UNSET:
            update_fields[Option.store] = payload.store_id
        if payload.name is not UNSET:
            update_fields[Option.name] = payload.name
        if payload.cheapest_drink is not UNSET:
            update_fields[Option.cheapest_drink] = payload.cheapest_drink
        if payload.cheapest_food is not UNSET:
            update_fields[Option.cheapest_food] = payload.cheapest_food
        if payload.cheapest_drink_bar is not UNSET:
            update_fields[Option.cheapest_drink_bar] = payload.cheapest_drink_bar
        if payload.price is not UNSET:
            update_fields[Option.price] = payload.price
        if payload.recep_start_time is not UNSET:
            update_fields[Option.recep_start_time] = payload.recep_start_time
        if payload.recep_end_time is not UNSET:
            update_fields[Option.recep_end_time] = payload.recep_end_time
        if payload.unit_time is not UNSET:
            update_fields[Option.unit_time] = payload.unit_time

        if not update_fields:
            option = self.read_by_id(id)
            if not option:
                raise RecordNotFoundError(f"Option not found: {id}")
            return option

        update_fields[Option.updated_at] = datetime.now(JST)

        with database.atomic():
            rows_updated = Option.update(update_fields).where(Option.id == id).execute()
            if rows_updated == 0:
                raise RecordNotFoundError(f"Option not found: {id}")
            updated_option = Option.get_by_id(id)
        return self._to_dto(updated_option)

    @handle_db_errors("delete option")
    def delete(self, id: int) -> None:
        with database.atomic():
            rows_deleted = Option.delete().where(Option.id == id).execute()
            if rows_deleted == 0:
                raise RecordNotFoundError(f"Option not found: {id}")
