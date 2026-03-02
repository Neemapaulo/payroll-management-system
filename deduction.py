class Deduction:
    def __init__(self, deduction_type, amount):
        self.deduction_type = deduction_type
        self.amount = amount

    def get_amount(self):
        return self.amount
