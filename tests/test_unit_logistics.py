import pytest

from logistics_cicd.service import LogisticsCICDService


# Тапсырма 3: CI/CD конвейеріне арналған 15 Unit Test
def test_01_health_status() -> None:
    svc = LogisticsCICDService()
    res = svc.health_status()
    assert res["status"] == "UP"
    assert res["orders"] == 0


def test_02_distance_almaty_astana() -> None:
    svc = LogisticsCICDService()
    assert svc.get_distance("Almaty", "Astana") == 1220


def test_03_distance_same_city_error() -> None:
    svc = LogisticsCICDService()
    with pytest.raises(ValueError, match="differ"):
        svc.get_distance("Almaty", "Almaty")


def test_04_distance_unknown_city_error() -> None:
    svc = LogisticsCICDService()
    with pytest.raises(ValueError, match="Unsupported"):
        svc.get_distance("Taraz", "Astana")


def test_05_validate_weight_boundaries() -> None:
    svc = LogisticsCICDService()
    assert svc.validate_weight(0.1) is True
    assert svc.validate_weight(1000.0) is True


def test_06_validate_weight_invalid() -> None:
    svc = LogisticsCICDService()
    with pytest.raises(ValueError):
        svc.validate_weight(0.0)
    with pytest.raises(ValueError):
        svc.validate_weight(1000.5)


def test_07_shipping_price_standard() -> None:
    svc = LogisticsCICDService()
    assert svc.calculate_shipping_price("Almaty", "Astana", 10.0, "standard") == 3664.0


def test_08_shipping_price_express() -> None:
    svc = LogisticsCICDService()
    assert svc.calculate_shipping_price("Almaty", "Shymkent", 5.0, "express") == 2878.0


def test_09_shipping_price_with_promo() -> None:
    svc = LogisticsCICDService()
    assert svc.calculate_shipping_price("Almaty", "Shymkent", 5.0, "express", "CI10") == 2590.2


def test_10_shipping_price_invalid_tariff_and_promo() -> None:
    svc = LogisticsCICDService()
    with pytest.raises(ValueError, match="Unknown tariff"):
        svc.calculate_shipping_price("Almaty", "Astana", 5.0, "vip_air")
    with pytest.raises(ValueError, match="Invalid promo"):
        svc.calculate_shipping_price("Almaty", "Astana", 5.0, "standard", "BAD99")


def test_11_tracking_number_generation_and_validation() -> None:
    svc = LogisticsCICDService()
    code = svc.build_tracking_number(1001)
    assert code == "KZ0001001"
    assert svc.is_valid_tracking_number(code) is True
    assert svc.is_valid_tracking_number("INVALID") is False
    with pytest.raises(ValueError):
        svc.build_tracking_number(0)


def test_12_create_shipment_success() -> None:
    svc = LogisticsCICDService()
    order = svc.create_shipment("client@logistics.kz", "Astana", "Karaganda", 20.0, "cargo")
    assert order["order_id"] == "ord-1001"
    assert order["price_kzt"] == 3164.0
    assert order["status"] == "created"


def test_13_create_shipment_invalid_email() -> None:
    svc = LogisticsCICDService()
    with pytest.raises(ValueError, match="email"):
        svc.create_shipment("invalid-email", "Almaty", "Astana", 2.0)


def test_14_status_transition_lifecycle() -> None:
    svc = LogisticsCICDService()
    order = svc.create_shipment("client@logistics.kz", "Almaty", "Astana", 5.0)
    oid = str(order["order_id"])
    assert svc.transition_status(oid, "in_transit") == "in_transit"
    assert svc.transition_status(oid, "delivered") == "delivered"
    with pytest.raises(ValueError):
        svc.transition_status(oid, "cancelled")
    with pytest.raises(KeyError):
        svc.transition_status("ord-9999", "in_transit")


def test_15_vat_invoice_calculation() -> None:
    svc = LogisticsCICDService()
    order = svc.create_shipment("client@logistics.kz", "Almaty", "Astana", 10.0, "standard")
    inv = svc.calculate_vat_invoice(str(order["order_id"]))
    assert inv["net_kzt"] == 3664.0
    assert inv["vat_kzt"] == 439.68
    assert inv["gross_kzt"] == 4103.68
    with pytest.raises(KeyError):
        svc.calculate_vat_invoice("ord-9999")
