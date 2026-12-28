DEFAULT_CHECKPOINT_DIVISOR = 64

# Existing code...

def compute_checkpoint_boundary(seq):
    return seq // DEFAULT_CHECKPOINT_DIVISOR
