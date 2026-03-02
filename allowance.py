class Allowance:
    def __init__(self, allowance_type, amount):
        self.allowance_type = allowance_type
        self.amount = amount

    def get_amount(self):
        return self.amount
