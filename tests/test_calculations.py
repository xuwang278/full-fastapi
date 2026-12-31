# name of the file needs to be prefixed with test_ for pytest to discover it
import pytest

from app.calculations import (
    add,
    subtract,
    multiply,
    divide,
    BankAccount,
    InsufficientFunds,
)


# a fixture is a function that runs before a test
@pytest.fixture
def zero_balance_account():
    print("Creating a zero balance account")
    return BankAccount()


@pytest.fixture
def bank_account():
    print("Creating a bank account with a balance of 50")
    return BankAccount(50)


# name of the function needs to be prefixed with test_ for pytest to discover it
@pytest.mark.parametrize(
    "num1, num2, expected",
    [
        (1, 2, 3),
        (3, 4, 7),
        (5, 6, 11),
        (7, 8, 15),
    ],
)
def test_add(num1, num2, expected):
    assert add(num1, num2) == expected


def test_subtract():
    assert subtract(3, 2) == 1


def test_multiply():
    assert multiply(3, 2) == 6


def test_divide():
    assert divide(6, 2) == 3.0


def test_bank_default_amount(zero_balance_account):
    print("Testing the default balance of a bank account")
    assert zero_balance_account.balance == 0.0


def test_bank_set_initial_amount(bank_account):
    print("Testing the initial balance of a bank account")
    assert bank_account.balance == 50


def test_withdraw(bank_account):
    bank_account.withdraw(40)
    assert bank_account.balance == 10


def test_deposit(bank_account):
    bank_account.deposit(40)
    assert bank_account.balance == 90


def test_collect_interest(bank_account):
    bank_account.collect_interest(0.1)
    assert round(bank_account.balance, 6) == 55.0


@pytest.mark.parametrize(
    "deposit, withdraw, expected",
    [(200, 100, 100), (50, 40, 10), (1200, 600, 600)],
)
def test_bank_transaction(zero_balance_account, deposit, withdraw, expected):
    zero_balance_account.deposit(deposit)
    zero_balance_account.withdraw(withdraw)
    assert zero_balance_account.balance == expected


def test_withdraw_insufficient_funds(bank_account):
    with pytest.raises(InsufficientFunds):
        bank_account.withdraw(100)
    # assert bank_account.balance == 50
