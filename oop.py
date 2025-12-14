""""build a User class that:
Has required attributes: name, email, age
Has an optional attribute: phone
Validates input:
name must not be empty
email must contain @
age must be a positive integer
Has a method is_adult() that returns True if age ≥ 18
Demonstrates all cases"""

class User():
    phone = ""
    def __init__(self,name,email,age,phone = " "):

        if name == "" :
            raise  ValueError("must enter a name ")
        if "@" not in email :
            raise ValueError("Invalid email format")
        if self.age < 0 :
            raise   ValueError(" must enter a positive value for age ")
        self.name = name
        self.email = email
        self.age = age
        self.phone  = phone
    def isAdult(self):
        True if self.age >= 18 else False


try:
    User1 = User("Ahmad" , "ahmad", 20)
except ValueError :
    print("some thing wrong ")


