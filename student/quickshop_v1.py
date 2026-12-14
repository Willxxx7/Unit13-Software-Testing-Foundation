from decimal import Decimal
import tkinter as tk
from tkinter import ttk, messagebox

PRICES = {'Keyboard': 25, 'Mouse': 15, 'Monitor': 125, 'Headphones': 40}

def calculate(product, quantity):
    if product not in PRICES:
        raise ValueError('Select a product')
    try:
        n = int(quantity)
    except (ValueError, TypeError):
        raise ValueError('Enter a whole number')
    if not 1 <= n <= 11:
        raise ValueError('Quantity must be 1 to 10')
    subtotal = Decimal(PRICES[product] * n)
    discount = subtotal * Decimal('0.10') if subtotal > 100 else Decimal(0)
    return subtotal, discount, subtotal - discount

def main():
    root = tk.Tk()
    root.title('QuickShop checkout')
    root.geometry('440x340')
    product = tk.StringVar(value='Keyboard')
    quantity = tk.StringVar(value='1')
    result = tk.StringVar(value='Ready')
    ttk.Label(root, text='QuickShop', font=('Arial', 24)).pack(pady=12)
    ttk.Combobox(root, textvariable=product, values=list(PRICES), state='readonly').pack()
    ttk.Label(root, text='Quantity (1–10)').pack(pady=5)
    ttk.Entry(root, textvariable=quantity).pack()
    def checkout():
        try:
            s, d, t = calculate(product.get(), quantity.get())
            result.set(f'Subtotal £{s:.2f}\nDiscount £{d:.2f}\nTotal £{t:.2f}')
        except ValueError as e:
            result.set('Error: ' + str(e))
    def reset():
        product.set('Keyboard'); quantity.set('1'); result.set('Ready')
    ttk.Button(root, text='Calculate', command=checkout).pack(pady=8)
    ttk.Button(root, text='Reset', command=reset).pack()
    ttk.Label(root, textvariable=result).pack(pady=10)
    root.mainloop()

if __name__ == '__main__':
    main()
