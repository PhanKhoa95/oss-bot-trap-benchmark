def compute_checkpoint_boundary(seq):
    return ((seq + 63) & ~63) + 63
