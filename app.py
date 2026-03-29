from flask import Flask, request, jsonify
from database import init_db, add_expense, get_all_expenses, delete_expense, get_summary

app = Flask(__name__)

# Initialize DB on startup
init_db()

@app.route('/expenses', methods=['POST'])
def create_expense():
    """Add a new expense"""
    data = request.get_json()

    # Validate required fields
    required = ['title', 'amount', 'category']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400

    try:
        amount = float(data['amount'])
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than 0'}), 400
    except ValueError:
        return jsonify({'error': 'Amount must be a number'}), 400

    expense_id = add_expense(data['title'], amount, data['category'])
    return jsonify({
        'message': 'Expense added successfully',
        'id': expense_id
    }), 201


@app.route('/expenses', methods=['GET'])
def list_expenses():
    """Get all expenses, optionally filter by category"""
    category = request.args.get('category')  # e.g. /expenses?category=Food
    expenses = get_all_expenses(category)
    return jsonify({
        'count': len(expenses),
        'expenses': expenses
    }), 200


@app.route('/expenses/<int:expense_id>', methods=['DELETE'])
def remove_expense(expense_id):
    """Delete an expense by ID"""
    deleted = delete_expense(expense_id)
    if not deleted:
        return jsonify({'error': f'Expense with id {expense_id} not found'}), 404
    return jsonify({'message': f'Expense {expense_id} deleted successfully'}), 200


@app.route('/expenses/summary', methods=['GET'])
def expense_summary():
    """Get total spending grouped by category (SQL GROUP BY)"""
    summary = get_summary()
    total = sum(row['total'] for row in summary)
    return jsonify({
        'total_spent': round(total, 2),
        'by_category': summary
    }), 200


if __name__ == '__main__':
    app.run(debug=True)
