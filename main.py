import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "students.json"


class Person:
    """საბაზისო კლასი (მემკვიდრეობა და პოლიმორფიზმი)."""

    def __init__(self, name: str):
        self.name = name

    def info(self) -> str:
        return f"სახელი: {self.name}"


class Student(Person):
    """სტუდენტის კლასი (ინკაფსულაცია + მემკვიდრეობა)."""

    VALID_GRADES = {"A", "B", "C", "D", "F"}

    def __init__(self, name: str, roll_number: int, grade: str):
        super().__init__(name)
        self.roll_number = roll_number
        self._grade = ""
        self.grade = grade

    @property
    def grade(self) -> str:
        return self._grade

    @grade.setter
    def grade(self, value: str) -> None:
        cleaned = value.strip().upper()
        if cleaned not in self.VALID_GRADES:
            raise ValueError("შეფასება უნდა იყოს A, B, C, D ან F.")
        self._grade = cleaned

    def info(self) -> str:
        return f"#{self.roll_number} | {self.name} | შეფასება: {self._grade}"

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "roll_number": self.roll_number,
            "grade": self._grade,
        }


def load_students() -> list[Student]:
    if not DATA_FILE.exists():
        return []
    try:
        items = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

    students: list[Student] = []
    for d in items:
        try:
            students.append(Student(d["name"], int(d["roll_number"]), d["grade"]))
        except (KeyError, ValueError, TypeError):
            continue
    return students


def save_students(students: list[Student]) -> None:
    payload = [s.to_dict() for s in students]
    DATA_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def read_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("შეიყვანეთ ვალიდური მთელი რიცხვი.")


def find_student(students: list[Student], roll_number: int) -> Student | None:
    for s in students:
        if s.roll_number == roll_number:
            return s
    return None


def add_student(students: list[Student]) -> None:
    name = input("სტუდენტის სახელი: ").strip()
    if not name:
        print("სახელი არ შეიძლება იყოს ცარიელი.")
        return

    roll = read_int("სიის ნომერი: ")
    if roll <= 0 or find_student(students, roll) is not None:
        print("ნომერი უნდა იყოს დადებითი და უნიკალური.")
        return

    grade = input("შეფასება (A, B, C, D, F): ").strip()
    try:
        students.append(Student(name, roll, grade))
        save_students(students)
        print("სტუდენტი დაემატა.")
    except ValueError as e:
        print(f"შეცდომა: {e}")


def update_grade(students: list[Student]) -> None:
    roll = read_int("შეიყვანეთ სტუდენტის სიის ნომერი: ")
    student = find_student(students, roll)
    if not student:
        print("ამ ნომრით სტუდენტი ვერ მოიძებნა.")
        return

    new_grade = input("ახალი შეფასება (A, B, C, D, F): ").strip()
    try:
        student.grade = new_grade
        save_students(students)
        print("შეფასება განახლდა.")
    except ValueError as e:
        print(f"შეცდომა: {e}")


def main() -> None:
    students = load_students()
    while True:
        print("\n=== სტუდენტების მართვის სისტემა ===")
        print("1. ახალი სტუდენტის დამატება")
        print("2. ყველა სტუდენტის ნახვა")
        print("3. სტუდენტის ძებნა ნომრის მიხედვით")
        print("4. მოსწავლის შეფასების განახლება")
        print("0. გასვლა")

        choice = input("არჩევანი: ").strip()
        if choice == "1":
            add_student(students)
        elif choice == "2":
            if not students:
                print("სტუდენტების სია ცარიელია.")
            else:
                for s in students:
                    print(s.info())
        elif choice == "3":
            roll = read_int("შეიყვანეთ სიის ნომერი: ")
            student = find_student(students, roll)
            print(student.info() if student else "სტუდენტი ვერ მოიძებნა.")
        elif choice == "4":
            update_grade(students)
        elif choice == "0":
            save_students(students)
            break
        else:
            print("არასწორი არჩევანი.")


if __name__ == "__main__":
    main()