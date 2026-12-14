# Analiza sprzedaży aut z list IAAI

Przetwarzanie ZIP-ów z plikami CSV (listy sprzedaży IAAI): łączenie danych aukcji
(termin, oddział, stawki) i pojazdu (rocznik, marka, silnik, stan) w jedną
strukturę `Record`.

## Realizacja kryteriów

- **dataclasses (pydantic)** — modele w `src/models`: agregat `Record`
  składa się kompozycją z `Car` i `Sale`, a te z mniejszych DTO (`EngineSpec`,
  `CarCondition`, `SaleVenue`, ...). Walidacja i czyszczenie danych (waluty,
  przebieg, flagi YES/NO, rocznik) w validatorach pydantic.
- **Komunikaty** — zwykły `print()` z własnym prefiksem `[error]/[debug]`.
- **async/multithreading** — `src/ingest.py`: `asyncio.gather` +
  `asyncio.to_thread` równolegle czyta pliki CSV z archiwum.
- **SOLID / wzorce** — *Strategy* (`RowMapper` → `IaaiRowMapper`), *Dependency
  Injection* (`main.py` wstrzykuje mapper do `AsyncBatchLoader`), *Facade*
  (`src.models`, `src.mappers`). SRP: modele / mapowanie / ładowanie / prezentacja
  osobno; DIP/OCP: loader zależy od abstrakcji `RowMapper`.
- **Enum** — `src/models/enums.py`: `PowerSource`, `Gearbox`, `RunCondition`,
  `OdoState` (StrEnum z `_missing_` → bezpieczny fallback na `NOT_SPECIFIED`).
- **Testy** — `tests/test_mapper.py` (parsowanie znaczników czasu, konwersja do
  UTC, walidatory, fallbacki enum) oraz `tests/test_loader.py` (orkiestracja
  async, statystyki) — pytest + pytest-asyncio.
- **Typowanie** — pełne adnotacje (w tym generyki `List`, `Dict`, `Optional`).
- **Czas** — znaczniki w UTC (`datetime` ze strefą), wyświetlanie w czasie
  lokalnym (`src/present.py`, `astimezone()`).

## Uruchomienie

```bash
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

## Testy

```bash
.venv/bin/pytest tests/
```

## Diagram klas

```mermaid
classDiagram
    class Record { +car: Car +sale: Sale +is_bid_open: bool$ +short_label() }
    class Car { +vin +production_year +brand +model_name +engine: EngineSpec +condition: CarCondition +look: CarLook +registration: CarRegistration }
    class Sale { +sale_datetime +yard +lot_number +top_bid +estimated_value +seller: SaleSeller +rules: SaleRules +venue: SaleVenue +spot: LotSpot +currency }
    class SaleSeller { +name: str +kind: Optional~str~ }
    class SaleRules { +public_viewing: bool +timed_bidding: bool }
    class SaleVenue { +intake_time: Optional~datetime~ +offsite_sale: bool +sales_region: Optional~str~ }
    class LotSpot { +lane: Optional~str~ +spot_number: int +aisle: Optional~str~ +stall: Optional~str~ }
    class EngineSpec { +power_source: PowerSource +gearbox: Gearbox }
    class CarCondition { +mileage +run_condition: RunCondition +mileage_state: OdoState +has_keys }
    class CarLook { +paint +interior +body +subtype }
    class CarRegistration { +market_country +origin_country }
    class PowerSource { <<StrEnum>> +PETROL +DIESEL +HYBRID +ELECTRIC +FLEX +NOT_SPECIFIED }
    class Gearbox { <<StrEnum>> +AUTO +MANUAL +NOT_SPECIFIED }
    class RunCondition { <<StrEnum>> +RUN_AND_DRIVE +STARTS +DOES_NOT_RUN +NOT_SPECIFIED }
    class OdoState { <<StrEnum>> +ACTUAL +EXCEEDS_LIMITS +NOT_ACTUAL +NOT_SPECIFIED }
    class RowMapper { <<abstract>> +map_row(row, source_file)* }
    class IaaiRowMapper { +to_utc() +sale_year() }
    class AsyncBatchLoader { -_mapper: RowMapper +load_all() +summarize() }
    class LocalTimePresenter { +render(obj)$ }
    Record *-- Car
    Record *-- Sale
    Car *-- EngineSpec
    Car *-- CarCondition
    Car *-- CarLook
    Car *-- CarRegistration
    Sale *-- SaleSeller
    Sale *-- SaleRules
    Sale *-- SaleVenue
    Sale *-- LotSpot
    RowMapper <|-- IaaiRowMapper
    AsyncBatchLoader o-- RowMapper
    EngineSpec ..> PowerSource
    EngineSpec ..> Gearbox
    CarCondition ..> RunCondition
    CarCondition ..> OdoState
    SaleVenue ..> LocalTimePresenter
    Sale ..> LocalTimePresenter
```

## Struktura

```
cars/
├── data/iaai.zip          # dane źródłowe
├── src/
│   ├── models/            # DTO + enumy (pydantic dataclasses)
│   ├── mappers/           # Strategy: mapowanie wiersza CSV -> listing
│   ├── ingest.py          # AsyncBatchLoader (asyncio + wątki)
│   └── present.py         # prezentacja czasu lokalnego
├── tests/
├── main.py
└── requirements.txt
```
