from src.ledger_validator import verify_sequence_gap

def render_gap_json(gap_data):
    return {
        "sequence_gap": gap_data
    }
