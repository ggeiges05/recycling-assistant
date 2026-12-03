from functools import lru_cache
import re

import requests
from flask import Flask, jsonify, render_template, request

from airtable_data import load_recycling_data
from ai_response import create_response, find_ai_matches

app = Flask(__name__)


@lru_cache(maxsize=1)
def get_records():
    """Load Airtable once per server process."""
    return load_recycling_data()


def normalize_name(text):
    """Ignore capitalization, punctuation and repeated whitespace."""
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', text.casefold()).split())


def find_matching_items(query, records):
    exact_matches = set()
    partial_matches = set()
    query = normalize_name(query)
    search_words = query.split()

    if not search_words:
        return []

    for row in records:
        names = [row['item']]
        names.extend(
            alias.strip() for alias in row.get('aliases', '').split(';')
            if alias.strip()
        )

        for name in names:
            normalized_name = normalize_name(name)
            if query == normalized_name:
                exact_matches.add(row['item'])
            if all(word in normalized_name.split() for word in search_words):
                partial_matches.add(row['item'])

    return sorted(exact_matches or partial_matches)


def records_or_error():
    try:
        return get_records(), None

    except (
        requests.RequestException,
        RuntimeError,
        ValueError,
        KeyError
    ) as error:
        app.logger.error(
            "Airtable loading failed [%s]: %s",
            type(error).__name__,
            error
        )

        return None, (jsonify({
            "error": "Recycling information is temporarily unavailable."
        }), 503)

    

@app.get('/')
def home():
    return render_template('index.html')


@app.get('/api/search')
def search():
    query = request.args.get('q', '').strip()

    if not normalize_name(query):
        return jsonify({'error': 'Enter an item name.'}), 400
    if len(query) > 150:
        return jsonify({'error': 'Keep the item name under 150 characters.'}), 400

    records, error = records_or_error()
    if error is not None:
        return error

    # 1. Use the existing search first. No Gemini request for these matches.
    matches = find_matching_items(query, records)
    if matches:
        return jsonify({
            'matches': matches,
            'match_method': 'database',
            'message': 'Choose the item that matches what you have.'
        })

    # 2. Ask AI only when names and aliases did not match.
    try:
        matches = find_ai_matches(query, records)
    except (requests.RequestException, RuntimeError, ValueError, KeyError):
        return jsonify({
            'matches': [],
            'match_method': 'unavailable',
            'message': (
                'No name or alias matched, and AI matching is unavailable. '
                'Try another item name.'
            )
        })

    return jsonify({
        'matches': matches,
        'match_method': 'ai' if matches else 'none',
        'message': (
            'These are AI suggestions. Confirm the exact item and material '
            'before continuing.' if matches else
            'No suitable item was found. Try a more specific description.'
        )
    })


@app.get('/api/conditions')
def conditions():
    item_name = request.args.get('item', '').strip()
    records, error = records_or_error()
    if error is not None:
        return error

    matches = [
        {'id': number, 'condition': row['condition']}
        for number, row in enumerate(records) if row['item'] == item_name
    ]
    if not matches:
        return jsonify({'error': 'That item was not found.'}), 404
    return jsonify({'conditions': matches})


@app.post('/api/guidance')
def guidance():
    submitted = request.get_json(silent=True)
    if not isinstance(submitted, dict):
        return jsonify({'error': 'Invalid request.'}), 400

    record_number = submitted.get('id')
    records, error = records_or_error()
    if error is not None:
        return error
    if type(record_number) is not int or not 0 <= record_number < len(records):
        return jsonify({'error': 'Select a valid condition.'}), 400

    selected = records[record_number]
    try:
        explanation = create_response(selected)
        ai_available = True
    except (requests.RequestException, RuntimeError, ValueError):
        explanation = (
            'The explanation is unavailable. '
            'Use the stored instructions below.'
        )
        ai_available = False

    return jsonify({
        'item': selected['item'],
        'condition': selected['condition'],
        'category': selected['category'],
        'instruction': selected['instruction'],
        'source': selected['source'],
        'explanation': explanation,
        'ai_available': ai_available
    })


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
