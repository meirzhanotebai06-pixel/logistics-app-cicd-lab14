from __future__ import annotations

import os
import re

CITY_DISTANCES_KM: dict[str, int] = {
    "Almaty": 0,
    "Astana": 1220,
    "Shymkent": 690,
    "Karaganda": 1000,
    "Aktobe": 2200,
}

TARIFF_MULTIPLIERS: dict[str, float] = {
    "standard": 120.0,
    "express": 210.0,
    "cargo": 95.0,
}

DISCOUNT_CODES: dict[str, float] = {
    "CI10": 0.10,
    "LOGI20": 0.20,
}


class LogisticsCICDService:
    # Тапсырма 2: CI/CD конвейерінде тестіленетін LogisticsApp бизнес-сервисі
    def __init__(self, simulate_defect: bool | None = None) -> None:
        if simulate_defect is None:
            simulate_defect = os.environ.get("CI_INTENTIONAL_BUG", "0") == "1"
        self.simulate_defect = simulate_defect
        self.orders: dict[str, dict[str, object]] = {}
        self._counter = 1001

    def validate_weight(self, weight_kg: float) -> bool:
        if weight_kg < 0.1 or weight_kg > 1000.0:
            raise ValueError("Weight out of allowed range [0.1, 1000.0]")
        return True

    def get_distance(self, origin: str, destination: str) -> int:
        if origin not in CITY_DISTANCES_KM or destination not in CITY_DISTANCES_KM:
            raise ValueError("Unsupported city")
        if origin == destination:
            raise ValueError("Origin and destination must differ")
        return abs(CITY_DISTANCES_KM[destination] - CITY_DISTANCES_KM[origin])

    def calculate_shipping_price(
        self,
        origin: str,
        destination: str,
        weight_kg: float,
        tariff: str = "standard",
        promo_code: str | None = None,
    ) -> float:
        self.validate_weight(weight_kg)
        if tariff not in TARIFF_MULTIPLIERS:
            raise ValueError("Unknown tariff")
        dist = self.get_distance(origin, destination)
        base_price = 1000.0 + (dist * 1.2) + (weight_kg * TARIFF_MULTIPLIERS[tariff])

        # Тапсырма 13: Әдейі жасалған тест қатесі (Pipeline Failure демонстрациясы үшін)
        if self.simulate_defect and tariff == "express":
            base_price = 0.0

        if promo_code:
            if promo_code not in DISCOUNT_CODES:
                raise ValueError("Invalid promo code")
            base_price *= 1.0 - DISCOUNT_CODES[promo_code]
        return round(base_price, 2)

    def build_tracking_number(self, order_seq: int) -> str:
        if order_seq <= 0:
            raise ValueError("Order sequence must be positive")
        return f"KZ{order_seq:07d}"

    def is_valid_tracking_number(self, track_code: str) -> bool:
        return bool(re.match(r"^KZ\d{7}$", track_code))

    def create_shipment(
        self,
        client_email: str,
        origin: str,
        destination: str,
        weight_kg: float,
        tariff: str = "standard",
        promo_code: str | None = None,
    ) -> dict[str, object]:
        if "@" not in client_email:
            raise ValueError("Invalid client email")
        price = self.calculate_shipping_price(origin, destination, weight_kg, tariff, promo_code)
        seq = self._counter
        self._counter += 1
        order_id = f"ord-{seq}"
        track_code = self.build_tracking_number(seq)
        record: dict[str, object] = {
            "order_id": order_id,
            "client_email": client_email,
            "origin": origin,
            "destination": destination,
            "weight_kg": weight_kg,
            "tariff": tariff,
            "price_kzt": price,
            "status": "created",
            "track_code": track_code,
        }
        self.orders[order_id] = record
        return record

    def transition_status(self, order_id: str, next_status: str) -> str:
        if order_id not in self.orders:
            raise KeyError("Order not found")
        allowed_map: dict[str, list[str]] = {
            "created": ["in_transit", "cancelled"],
            "in_transit": ["delivered", "cancelled"],
            "delivered": [],
            "cancelled": [],
        }
        current = str(self.orders[order_id]["status"])
        if next_status not in allowed_map[current]:
            raise ValueError(f"Illegal status transition: {current} -> {next_status}")
        self.orders[order_id]["status"] = next_status
        return next_status

    def calculate_vat_invoice(self, order_id: str) -> dict[str, float]:
        if order_id not in self.orders:
            raise KeyError("Order not found")
        net = float(self.orders[order_id]["price_kzt"])
        vat = round(net * 0.12, 2)
        return {"net_kzt": net, "vat_kzt": vat, "gross_kzt": round(net + vat, 2)}

    def health_status(self) -> dict[str, object]:
        return {"service": "LogisticsApp-CICD", "status": "UP", "orders": len(self.orders)}
