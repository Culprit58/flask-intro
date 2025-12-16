from flask import Flask, jsonify, request, abort

# Initialize the Flask application
app = Flask(__name__)

# --- In-Memory Storage for Todos ---
# We'll use a list of dictionaries to store the todos.
# Each todo will have an 'id', 'title', and 'done' status.
todos = [
    {
        'id': 1,
        'title': 'Learn Flask basics',
        'done': False
    },
    {
        'id': 2,
        'title': 'Build the Todo API',
        'done': False
    }
]
# A counter to generate unique IDs for new todos
next_todo_id = 3

# --- Helper Function ---
def find_todo(todo_id):
    """Finds a todo by its ID."""
    return next((todo for todo in todos if todo['id'] == todo_id), None)

# --- API Endpoints ---

@app.route('/todos', methods=['GET'])
def get_all_todos():
    """
    GET /todos
    Returns a list of all todo items.
    """
    # jsonify converts the Python list/dict into a JSON response
    return jsonify({'todos': todos})

@app.route('/todos/<int:todo_id>', methods=['GET'])
def get_todo(todo_id):
    """
    GET /todos/<id>
    Returns a specific todo item by its ID.
    Aborts with 404 if the todo is not found.
    """
    todo = find_todo(todo_id)
    if todo is None:
        # Use abort to send an HTTP error code (404 Not Found)
        abort(404)
    return jsonify(todo)

@app.route('/todos', methods=['POST'])
def create_todo():
    """
    POST /todos
    Creates a new todo item.
    Expects a JSON body with at least a 'title' field.
    Returns the newly created todo item with a 201 status code.
    """
    # Ensure the request data is JSON
    if not request.json or 'title' not in request.json:
        # Abort with a 400 Bad Request error
        abort(400)

    global next_todo_id
    
    # Create the new todo dictionary
    new_todo = {
        'id': next_todo_id,
        'title': request.json['title'],
        # Optional: check for 'done' status in the request, default to False
        'done': request.json.get('done', False)
    }

    # Add the new todo to the in-memory list
    todos.append(new_todo)
    
    # Increment the ID counter for the next todo
    next_todo_id += 1

    # Return the new todo with a 201 Created status
    return jsonify(new_todo), 201

@app.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    """
    PUT /todos/<id>
    Updates an existing todo item by its ID.
    Expects a JSON body with fields to update ('title' or 'done').
    Aborts with 404 if not found or 400 if the request data is invalid.
    """
    todo = find_todo(todo_id)
    if todo is None:
        abort(404) # Not Found

    # Check for valid JSON data and types for the update
    if not request.json:
        abort(400) # Bad Request
    if 'title' in request.json and not isinstance(request.json['title'], str):
        abort(400)
    if 'done' in request.json and not isinstance(request.json['done'], bool):
        abort(400)

    # Update the todo item with new data from the request
    if 'title' in request.json:
        todo['title'] = request.json['title']
    if 'done' in request.json:
        todo['done'] = request.json['done']

    # Return the updated todo item
    return jsonify(todo)

@app.route('/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    """
    DELETE /todos/<id>
    Deletes a specific todo item by its ID.
    Aborts with 404 if the todo is not found.
    """
    todo = find_todo(todo_id)
    if todo is None:
        abort(404) # Not Found
    
    # Remove the todo item from the global list
    todos.remove(todo)
    
    # Return an empty response with a 204 No Content status for success
    return '', 204

# --- Error Handlers ---
@app.errorhandler(404)
def not_found(error):
    """Custom handler for 404 Not Found errors."""
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(400)
def bad_request(error):
    """Custom handler for 400 Bad Request errors."""
    return jsonify({'error': 'Bad request'}), 400


# --- Run the Application ---
# This block ensures the application runs only when the script is executed directly
if __name__ == '__main__':
    # 'debug=True' is great for development as it provides a debugger
    # and automatically reloads the server on code changes.
    app.run(debug=True)

