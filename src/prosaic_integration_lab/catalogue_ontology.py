"""Exact SDK families supporting catalogue ontology and the inherited Lab gates."""

TRAIN = {
    'b3-prosaic': '0.5.1',
    'b3-prosaic-harness': '0.9.18',
    'b3-prosaic-runtime': '0.9.23',
    'b3-prosaic-runtime-postgres': '0.3.0',
    'b3-prosaic-harness-postgres': '0.4.5',
}

SANDBOX_RELEASE_TRAIN = {
    **TRAIN,
    'b3-prosaic-runtime': '0.9.27',
    'b3-prosaic-harness': '0.9.20',
}
GUARDED_RECOVERY_RELEASE_TRAIN = {
    **SANDBOX_RELEASE_TRAIN,
    'b3-prosaic-runtime': '0.9.28',
    'b3-prosaic-harness-postgres': '0.4.6',
}
CONSTRAINED_CORRECTION_RELEASE_TRAIN = {
    **GUARDED_RECOVERY_RELEASE_TRAIN,
    'b3-prosaic-runtime': '0.9.31',
    'b3-prosaic-harness': '0.9.22',
}
CURRENT_RELEASE_TRAIN = {
    **CONSTRAINED_CORRECTION_RELEASE_TRAIN,
    'b3-prosaic-runtime': '0.9.32',
    'b3-prosaic-harness': '0.9.23',
}
SANDBOX_RELEASE_TRAINS = (
    SANDBOX_RELEASE_TRAIN,
    GUARDED_RECOVERY_RELEASE_TRAIN,
    CONSTRAINED_CORRECTION_RELEASE_TRAIN,
    CURRENT_RELEASE_TRAIN,
)
ONTOLOGY_TRAINS = (TRAIN, *SANDBOX_RELEASE_TRAINS)
