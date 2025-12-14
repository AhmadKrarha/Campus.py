from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import datetime

class Person(ABC):
    def __init__(self, person_id, name):
        if not person_id or not name:
            raise ValueError("Person ID and name must be non-empty")
        
        self._id = person_id
        self._name = name
    
    @property
    def id(self):
        return self._id
    
    @property
    def name(self):
        return self._name

    def __eq__(self, other):
        if not isinstance(other, Person):
            return NotImplemented
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)
    
    @abstractmethod
    def describe(self) :
        pass

class Student(Person):
    def __init__(self, person_id, name, initial_balance=0.0):
        super().__init__(person_id, name)
        self.wallet = Wallet(initial_balance)
        self._progress = 0.0
        self.enrolled_courses: List["Course"] = []
        self.borrowed_resources: List["Resource"] = []

    @property
    def progress(self):
        return self._progress

    @progress.setter
    def progress(self, value):
        if not 0.0 <= value <= 100.0:
            raise ValueError("Progress must be between 0 and 100")
        self._progress = value

    def needs_resource(self) :
        return len(self.borrowed_resources) < 2

    def add_funds(self, amount):
        self.wallet.deposit(amount)

    def describe(self) :
        return f"Student {self.name} | balance: {self.wallet.balance:.2f}"

    def request_enrollment(self, course):
        course.enroll(self)

    def request_resource(self, resource, mentor) :
        approved = mentor.approve_borrow(self, resource)
        if approved:
            resource.mark_borrowed()
            self.borrowed_resources.append(resource)
            self.wallet.log_action(
                f"Resource borrowed: {resource.type} ({resource.id})"
            )
        return approved

class Mentor(Person):
    def __init__(self, person_id, name, expertise):
        super().__init__(person_id, name)
        if not expertise:
            raise ValueError("Expertise must be provided")
        self.expertise = expertise
        self.approval_count = 0

    def approve_request(self):
        self.approval_count += 1

    def describe(self) :
        return f"Mentor {self.name} (expertise: {self.expertise})"
    
    def approve_borrow(self, student, resource):
        if not resource.is_available:
            return False
        self.approval_count += 1
        return True

class PremiumStudent(Student):
    def __init__(self, person_id, name, initial_balance=0.0, preferred_mentor =  None) :
        super().__init__(person_id, name, initial_balance)
        self.preferred_mentor = preferred_mentor

    def request_enrollment(self, course):
        if self.preferred_mentor:
            print(f"[Premium] Matching {self.name} with mentor {self.preferred_mentor.name}")
        super().request_enrollment(course)
        print(f"[Premium] {self.name} enrolled with priority access")

class AuditMixin:
    def __init__(self) :
        self._audit_log = []

    def log_action(self, message) :
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._audit_log.append(f"[{timestamp}] {message}")

    @property
    def audit_log(self) :
        return list(self._audit_log)
    
class Wallet(AuditMixin):
    def __init__(self, initial_balance = 0.0) :
        super().__init__()
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")
        self._balance = initial_balance

    @property
    def balance(self) :
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount
        self.log_action(f"Deposited {amount:.2f}")

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self._balance:
            raise ValueError("Insufficient balance")
        self._balance -= amount
        self.log_action(f"Withdrew {amount:.2f}")

    def transfer(self, target_wallet , amount) :
        self.withdraw(amount)
        target_wallet.deposit(amount)
        self.log_action(f"Transferred {amount:.2f} to another wallet")

class Course:
    max_students = 3  

    def __init__(self, name, price, mentor):
        if not name:
            raise ValueError("Course name cannot be empty")
        if price < 0:
            raise ValueError("Course price cannot be negative")
        self.name = name
        self.price = price
        self.mentor = mentor
        self.current_students = []  

    def enroll(self, student):
        if len(self.current_students) >= Course.max_students:
            raise ValueError("Course is full")
        if student in self.current_students:
            raise ValueError("Student already enrolled")
        if self.price > 0:
            student.wallet.withdraw(self.price)
        self.current_students.append(student)
        student.enrolled_courses.append(self)  

    def __str__(self):
        return f"{self.name} (mentor: {self.mentor.name})"

class Resource:
    def __init__(self, resource_id, resource_type):
        if not resource_id or not resource_type:
            raise ValueError("Resource ID and type must be provided")
        self.id = resource_id
        self.type = resource_type
        self._available = True

    @property
    def is_available(self):
        return self._available

    def mark_borrowed(self):
        if not self._available:
            raise ValueError("Resource is already borrowed")
        self._available = False

    def mark_returned(self):
        if self._available:
            raise ValueError("Resource is already available")  
        self._available = True

    def __str__(self):
        status = "available" if self.is_available else "borrowed"
        return f"Resource(id={self.id}, type={self.type}, status={status})"

class ResourceCatalog:
    def __init__(self):
        self._resources: list[Resource] = []

    def add(self, resource: Resource) -> None:
        self._resources.append(resource)

    def __len__(self) :
        return len(self._resources)

    def __iter__(self):
        return iter(self._resources)

    def allocate(self, requester) :
        if not hasattr(requester, "needs_resource"):
            raise TypeError("Requester must implement needs_resource()")
        if not hasattr(requester, "id"):
            raise TypeError("Requester must have an id")

        if not requester.needs_resource():
            return False

        for resource in self._resources:
            if resource.is_available:
                resource.mark_borrowed()
                return True

        return False

class Report:
    def __init__(self,students,premium,mentor_approvals,catalog_size) :
        self.students = students
        self.premium = premium
        self.mentor_approvals = mentor_approvals
        self.catalog_size = catalog_size

    @classmethod
    def from_students(cls,students,catalog):
        premium_count = sum(
            isinstance(s, PremiumStudent) for s in students
        )

        mentor_approvals = sum(
            mentor.approval_count
            for mentor in {
                s.preferred_mentor
                for s in students
                if isinstance(s, PremiumStudent) and s.preferred_mentor
            }
        )

        return cls(
            students=len(students),
            premium=premium_count,
            mentor_approvals=mentor_approvals,
            catalog_size=len(catalog)
        )

    @staticmethod
    def format_currency(amount: float) -> str:
        return f"{amount:.2f} credits"

    def __add__(self, other: "Report") -> "Report":
        if not isinstance(other, Report):
            return NotImplemented

        return Report(
            self.students + other.students,
            self.premium + other.premium,
            self.mentor_approvals + other.mentor_approvals,
            self.catalog_size + other.catalog_size
        )

    def __str__(self) -> str:
        return (
            f"REPORT: students={self.students} | "
            f"premium={self.premium} | "
            f"mentor_approvals={self.mentor_approvals} | "
            f"catalog_size={self.catalog_size}"
        )
def run_demo():
    print("============================================\n")

    mentor = Mentor("M-001", "Omar", "Python")
    print("============================================\n")

    
    student1 = Student("S-001", "Zahra", initial_balance=500)
    student2 = PremiumStudent(
        "S-002",
        "Malik",
        initial_balance=600,
        preferred_mentor=mentor
    )
    

    students = [student1, student2]

    print("============================================\n")

    course1 = Course("Python", 150, mentor)
    course2 = Course("Data Structures", 100, mentor)
    course3 = Course("OOP Design", 120, mentor)

    print("============================================\n")

    student1.request_enrollment(course1)
    student2.request_enrollment(course1)

    print(f"Enrolled: {student1.name} -> {course1}")
    print(f"Enrolled: {student2.name} -> {course1}\n")

    print("============================================\n")
    print("Wallet balances BEFORE transfer:")
    print(student1.describe())
    print(student2.describe())

    student2.wallet.transfer(student1.wallet, 150)

    print("\nWallet balances AFTER transfer:")
    print(student1.describe())
    print(student2.describe())
    print()

    print("============================================\n")
    resource1 = Resource("R-001", "Lab")
    resource2 = Resource("R-002", "3D Printer")
    resource3 = Resource("R-003", "Book")

    print("============================================\n")
    catalog = ResourceCatalog()
    catalog.add(resource1)
    catalog.add(resource2)
    catalog.add(resource3)

    print("============================================\n")
    approved = student1.request_resource(resource2, mentor)
    print(
        f"Resource {'Approved' if approved else 'Denied'}: "
        f"{resource2.type} for {student1.name} by Mentor {mentor.name}"
    )

    print("============================================\n")
    print(f"\nCatalog ({len(catalog)} items):")
    for res in catalog:
        print(res)

    print("============================================\n")
    report = Report.from_students(students, catalog)
    print("\n" + str(report))




run_demo()