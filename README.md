# Budget Tracker API

REST API for tracking income and expenses with category filtering and balance summary.

## Setup
```bash
pip install -r requirements.txt
python app.py
```

## Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/transactions` | List all (filter: `?category=food&type=expense`) |
| POST | `/transactions` | Add transaction |
| PUT | `/transactions/<id>` | Update transaction |
| DELETE | `/transactions/<id>` | Delete transaction |
| GET | `/summary` | Income/expense totals + balance |

## Example
```bash
# Add expense
curl -X POST http://localhost:5000/transactions \
  -H "Content-Type: application/json" \
  -d '{"description": "Groceries", "amount": 85.50, "category": "food", "type": "expense"}'

# Get summary
curl http://localhost:5000/summary
```
