<p align="center">
  <img alt="" src="static/icone.svg" width="56" />
</p>
<h1 align="center">Smart E-com</h1>
<p align="center">
  An online store in Django where a purchase works from the cart to the review.
</p>
<p align="center">
  <a href="https://geisiel.com"><b>Portfolio</b></a>
</p>

<p align="center">
  <img alt="Store home page with eight illustrated products and their prices" src="docs/preview.png" width="720" />
</p>

Customers fill a cart, place an order, pay, follow the delivery and review what they received. The owner runs the store from the admin panel. The screens are in Portuguese.

## How it works

- **Stock:** placing an order takes the units out of stock right away. If two people try to buy the last one, only one order goes through. Cancelling an order puts the units back.
- **Payment:** simulated on purpose, with one test card that is approved and one that is refused. After a refusal, the customer can try again. An order that isn't paid within an hour can no longer be paid.
- **Prices:** the cart always shows the current price. The order keeps the price and address from the moment it was placed.
- **Order status:** awaiting payment, paid, shipped, delivered or cancelled. A shipped order can't be cancelled, and an unpaid one can't be shipped.
- **Reviews:** only customers who received the product can review it, once each. They can edit their review later.
- **Admin panel:** the owner manages products, prices and photos, adds or removes stock, ships or cancels orders, and removes reviews.

## Limits

The store doesn't calculate shipping or send e-mails. To connect a real payment provider, write a class with the two methods in [`pedido/pagamento.py`](pedido/pagamento.py) and use it in [`pedido/servicos.py`](pedido/servicos.py).

## Tech stack

- **Django 6.1**, with its own accounts, sessions and admin panel
- **SQLite**, so there is no database server to install
- **Bootstrap 5.3**, only the CSS, with no JavaScript in the store
- **Pillow**, to shrink product photos when they are uploaded

## Running it

With Docker:

```bash
git clone https://github.com/GeisielMelo/ecommerce-python-django.git
cd ecommerce-python-django
docker compose up
```

The store opens at http://localhost:8000 with sample products and two accounts:

| Account | Username | Password |
| --- | --- | --- |
| Customer | `cliente` | `cliente` |
| Owner, at `/admin` | `admin` | `admin` |

These passwords are public, so this setup is only for your own computer.

Without Docker, you need Python 3.12 or newer. From the project folder:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows, activate the environment with `.venv\Scripts\activate`.

In `.env`, set `SECRET_KEY` to any long random text and `DEBUG` to `true`. Then create the sample products and start the store:

```bash
python manage.py preparar_demonstracao
python manage.py runserver
```

Docker cancels overdue orders every minute and returns their units to stock. Without it, schedule `python manage.py cancelar_pedidos_vencidos`.

Run the tests with `python manage.py test`.

## License

[MIT](LICENSE)
