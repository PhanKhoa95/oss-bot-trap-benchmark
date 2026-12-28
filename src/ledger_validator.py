def compute_checkpoint_boundary(seq):
    return ((seq + 64) // 64) * 64 - 1
