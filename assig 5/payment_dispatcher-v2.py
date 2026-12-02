import uuid
from abc import ABC, abstractmethod
from typing import Dict, Type


class PaymentMethod(ABC):
    @abstractmethod
    def get_details(self) -> str:
        pass

    @abstractmethod
    def pay(self, amount: float) -> bool:
        pass


class RazorpayCardPayment(PaymentMethod):
    def __init__(self, card_number: str, cvv: str = "000", **kwargs):
        self.card_number = card_number.replace(" ", "").replace("-", "")
        self.cvv = cvv

    def get_details(self) -> str:
        masked = f"XXXX-XXXX-XXXX-{self.card_number[-4:]}" if len(self.card_number) >= 4 else "INVALID"
        return f"[Razorpay Card] {masked}"

    def pay(self, amount: float) -> bool:
        if amount <= 0 or not self.card_number.isdigit() or len(self.card_number) < 12:
            print(f"Transaction Declined: Invalid card credentials or amount for {self.get_details()}.")
            return False
        txn_id = f"rzp_card_{uuid.uuid4().hex[:8]}"
        print(f"Authorized {amount:.2f} via {self.get_details()} | Ref: {txn_id}")
        return True


class RazorpayUPIPayment(PaymentMethod):
    def __init__(self, upi_id: str, **kwargs):
        self.upi_id = upi_id.strip()

    def get_details(self) -> str:
        return f"[Razorpay UPI] {self.upi_id}"

    def pay(self, amount: float) -> bool:
        if amount <= 0 or "@" not in self.upi_id:
            print(f"Transaction Declined: Malformed UPI handle '{self.upi_id}'.")
            return False
        txn_id = f"rzp_upi_{uuid.uuid4().hex[:8]}"
        print(f"Authorized {amount:.2f} via {self.get_details()} | Ref: {txn_id}")
        return True


class StripeCardPayment(PaymentMethod):
    def __init__(self, card_number: str, token: str = "tok_visa", **kwargs):
        self.card_number = card_number.replace(" ", "").replace("-", "")
        self.token = token

    def get_details(self) -> str:
        last_four = self.card_number[-4:] if len(self.card_number) >= 4 else "0000"
        return f"[Stripe Card] **** {last_four} (Token: {self.token})"

    def pay(self, amount: float) -> bool:
        if amount <= 0 or not self.card_number.isdigit() or len(self.card_number) < 12:
            print(f"Stripe Charge Failed: Card verification failed for {self.get_details()}.")
            return False
        charge_id = f"ch_{uuid.uuid4().hex[:10]}"
        print(f"Captured {amount:.2f} via {self.get_details()} | Charge ID: {charge_id}")
        return True


class StripeUPIPayment(PaymentMethod):
    def __init__(self, upi_id: str, token: str = "src_upi_default", **kwargs):
        self.upi_id = upi_id.strip()
        self.token = token

    def get_details(self) -> str:
        return f"[Stripe UPI] {self.upi_id} (Token: {self.token})"

    def pay(self, amount: float) -> bool:
        if amount <= 0 or "@" not in self.upi_id:
            print(f"Stripe Charge Failed: Invalid UPI VPA '{self.upi_id}'.")
            return False
        intent_id = f"pi_{uuid.uuid4().hex[:10]}"
        print(f"Captured {amount:.2f} via {self.get_details()} | Intent: {intent_id}")
        return True


class FactoryPaymentMethod(ABC):
    factory: Dict[str, Type[PaymentMethod]] = {}

    @classmethod
    def register_method(cls, method_key: str, method_cls: Type[PaymentMethod]) -> None:
        cls.factory[method_key.lower()] = method_cls

    @classmethod
    def get_payment_object(cls, method_type: str, **kwargs) -> PaymentMethod:
        normalized = method_type.strip().lower()
        payment_cls = cls.factory.get(normalized)
        if payment_cls is None:
            supported = ", ".join(cls.factory.keys()) or "None"
            raise KeyError(f"Method '{method_type}' is not supported by {cls.__name__}. Supported: [{supported}]")
        return payment_cls(**kwargs)


class RazorpayFactory(FactoryPaymentMethod):
    factory: Dict[str, Type[PaymentMethod]] = {
        "card": RazorpayCardPayment,
        "upi": RazorpayUPIPayment,
    }


class StripeFactory(FactoryPaymentMethod):
    factory: Dict[str, Type[PaymentMethod]] = {
        "card": StripeCardPayment,
        "upi": StripeUPIPayment,
    }


class Aggregator(ABC):
    name: str
    processing_fee: float
    method_factory: Type[FactoryPaymentMethod]

    def calculate_payable(self, base_amount: float) -> float:
        return round(base_amount * (1 + self.processing_fee / 100.0), 2)

    def call_get_payment_object(self, method_type: str, amount: float, **kwargs) -> bool:
        payment_obj = self.method_factory.get_payment_object(method_type, **kwargs)
        print(f"Routing through {self.name} | Instrument: {payment_obj.get_details()}")
        return payment_obj.pay(amount)


class RazorpayAggregator(Aggregator):
    def __init__(self):
        self.name = "Razorpay"
        self.processing_fee = 2.0
        self.method_factory = RazorpayFactory


class StripeAggregator(Aggregator):
    def __init__(self):
        self.name = "Stripe"
        self.processing_fee = 2.9
        self.method_factory = StripeFactory


class AggregatorFactory:
    factory: Dict[str, Type[Aggregator]] = {
        "stripe": StripeAggregator,
        "razorpay": RazorpayAggregator,
    }

    @classmethod
    def register_aggregator(cls, key: str, aggregator_cls: Type[Aggregator]) -> None:
        cls.factory[key.strip().lower()] = aggregator_cls

    @classmethod
    def get_aggregator_object(cls, aggregator_name: str) -> Aggregator:
        normalized = aggregator_name.strip().lower()
        aggregator_cls = cls.factory.get(normalized)
        if aggregator_cls is None:
            available = ", ".join(cls.factory.keys())
            raise ValueError(f"Unknown gateway '{aggregator_name}'. Choose from: {available}")
        return aggregator_cls()


def prompt_credentials(method_type: str) -> Dict[str, str]:
    normalized = method_type.strip().lower()
    if normalized == "card":
        card_num = input("Enter Card Number (12-16 digits): ").strip()
        token_or_cvv = input("Enter Security Code / Token (optional): ").strip()
        return {"card_number": card_num, "cvv": token_or_cvv or "000", "token": token_or_cvv or "tok_live"}
    if normalized == "upi":
        upi_id = input("Enter UPI ID (e.g., user@bank): ").strip()
        token = input("Enter Session Token (optional): ").strip()
        return {"upi_id": upi_id, "token": token or "src_upi_live"}
    return {}


def run_checkout_cli() -> None:
    print("--------------------------------------------------")
    print("       PAYMENT GATEWAY DISPATCHER (CLI)           ")
    print("--------------------------------------------------")

    while True:
        gateway_choice = input(f"Select Aggregator ({'/'.join(AggregatorFactory.factory.keys())}): ").strip()
        try:
            aggregator = AggregatorFactory.get_aggregator_object(gateway_choice)
            break
        except ValueError as err:
            print(f"[Input Error] {err}\n")

    method_choice = input("Select Payment Method (card/upi): ").strip().lower()
    credentials = prompt_credentials(method_choice)

    while True:
        try:
            base_amount = float(input("Enter Transaction Amount: ").strip())
            if base_amount <= 0:
                print("[Input Error] Amount must be greater than zero.\n")
                continue
            break
        except ValueError:
            print("[Input Error] Please enter a valid numeric amount.\n")

    total_charge = aggregator.calculate_payable(base_amount)
    print(f"\nBase Amount   : {base_amount:.2f}")
    print(f"Gateway Fee   : {aggregator.processing_fee}% (+{total_charge - base_amount:.2f})")
    print(f"Final Payable : {total_charge:.2f}\n")

    try:
        is_paid = aggregator.call_get_payment_object(method_choice, total_charge, **credentials)
        status = "SUCCESS" if is_paid else "FAILED"
        print(f"\nTransaction Status: {status}")
    except KeyError as err:
        print(f"\n[Routing Error] {err}")


if __name__ == "__main__":
    run_checkout_cli()
