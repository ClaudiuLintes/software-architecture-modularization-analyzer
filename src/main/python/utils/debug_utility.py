DEBUG = True  # master switch

DEBUG_FLAGS = {
    "pipeline": True,
    "DataLoader": True,
    "DataSaver": True,
    "PipelineStep": True,
    "step0": True,
    "step1": True,
    "step2": True,
    "step3": True,
    "step4": True,
}

def debug_print(flag_name: str, *args, **kwargs):
    if not DEBUG:
        return
    if not DEBUG_FLAGS.get(flag_name, False):
        return
    print(*args, **kwargs)

