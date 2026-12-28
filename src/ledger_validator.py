def verify_sequence_gap(headers):
    for idx in range(len(headers) - 1):
        if 'seq' not in headers[idx]:
            raise KeyError("missing seq key in header")
        if headers[idx]['seq'] + 1 != headers[idx + 1]['seq']:
            raise ValueError("sequence gap detected")
