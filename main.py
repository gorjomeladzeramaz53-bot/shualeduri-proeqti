import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "accounts.json"


class Account:
    """საბაზისო ანგარიშის კლასი (ინკაფსულაცია)."""

    def __init__(self, username: str, pin: str, balance: float = 0.0, role: str = "client"):
        self.username = username
        self._pin = pin
        self._balance = float(balance)
        self.role = role

    @property
    def balance(self) -> float:
        return self._balance

    def check_pin(self, pin: str) -> bool:
        return self._pin == pin

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("თანხა 0-ზე მეტი უნდა იყოს.")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0 or amount > self._balance:
            raise ValueError("არასაკმარისი თანხა ან არასწორი ოდენობა.")
        self._balance -= amount

    def menu_label(self) -> str:
        return f"{self.username} ({self.role}) | ბალანსი: {self._balance:.2f} ₾"

    def to_dict(self) -> dict:
        return {
            "username": self.username,
            "pin": self._pin,
            "balance": round(self._balance, 2),
            "role": self.role,
        }


class VipAccount(Account):
    """მემკვიდრეობა და პოლიმორფიზმი: 1% ბონუსი შეტანისას."""

    def __init__(self, username: str, pin: str, balance: float = 0.0):
        super().__init__(username, pin, balance, role="vip")

    def deposit(self, amount: float) -> None:
        super().deposit(amount * 1.01)

    def menu_label(self) -> str:
        return f"VIP {self.username} | ბალანსი: {self._balance:.2f} ₾"


def load_data() -> dict[str, Account]:
    """კითხულობს ანგარიშებს accounts.json-დან."""
    if not DATA_FILE.exists():
        acc = {"admin": Account("admin", "0000", 0.0, "admin")}
        save_data(acc)
        return acc

    try:
        items = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        items = []

    accounts: dict[str, Account] = {}
    for d in items:
        cls = VipAccount if d.get("role") == "vip" else Account
        accounts[d["username"]] = cls(d["username"], d["pin"], d.get("balance", 0.0))
        if d.get("role") == "admin":
            accounts[d["username"]].role = "admin"
    return accounts


def save_data(accounts: dict[str, Account]) -> None:
    """ინახავს ანგარიშებს accounts.json-ში."""
    payload = [acc.to_dict() for acc in accounts.values()]
    DATA_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def get_amount(prompt: str) -> float:
    """რიცხვის უსაფრთხო წაკითხვა."""
    while True:
        try:
            return float(input(prompt).strip().replace(",", "."))
        except ValueError:
            print("შეიყვანეთ ვალიდური რიცხვი.")


def register(accounts: dict[str, Account]) -> None:
    """ახალი მომხმარებლის რეგისტრაცია."""
    name = input("სახელი: ").strip()
    pin = input("4-ნიშნა PIN: ").strip()
    if not name or name in accounts or not (pin.isdigit() and len(pin) == 4):
        print("არასწორი მონაცემები ან სახელი უკვე დაკავებულია.")
        return

    acc_type = input("ტიპი (1 - სტანდარტული, 2 - VIP): ").strip()
    start_bal = get_amount("საწყისი ბალანსი: ")
    if start_bal < 0:
        print("ბალანსი არ შეიძლება იყოს უარყოფითი.")
        return

    accounts[name] = VipAccount(name, pin, start_bal) if acc_type == "2" else Account(name, pin, start_bal)
    save_data(accounts)
    print("ანგარიში შეიქმნა.")


def session(acc: Account, accounts: dict[str, Account]) -> None:
    """დალოგინებული მომხმარებლის მენიუ."""
    while True:
        print(f"\n--- {acc.menu_label()} ---")
        print("1. ბალანსი | 2. შეტანა | 3. გატანა | 0. გამოსვლა")
        choice = input("არჩევანი: ").strip()
        try:
            if choice == "1":
                print(f"ბალანსი: {acc.balance:.2f} ₾")
            elif choice == "2":
                acc.deposit(get_amount("შესატანი თანხა: "))
                save_data(accounts)
            elif choice == "3":
                acc.withdraw(get_amount("გასატანი თანხა: "))
                save_data(accounts)
            elif choice == "0":
                break
            else:
                print("არასწორი არჩევანი.")
        except ValueError as e:
            print(f"შეცდომა: {e}")


def main() -> None:
    """მთავარი მენიუ."""
    accounts = load_data()
    while True:
        print("\n=== ბანკომატი ===")
        print("1. შესვლა | 2. რეგისტრაცია | 0. გასვლა")
        choice = input("არჩევანი: ").strip()
        if choice == "1":
            name = input("სახელი: ").strip()
            pin = input("PIN: ").strip()
            acc = accounts.get(name)
            if acc and acc.check_pin(pin):
                session(acc, accounts)
            else:
                print("სახელი ან PIN არასწორია.")
        elif choice == "2":
            register(accounts)
        elif choice == "0":
            save_data(accounts)
            break
        else:
            print("არასწორი არჩევანი.")


if __name__ == "__main__":
    main()