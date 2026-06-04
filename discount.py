# Discount percentage mapping per tier code
DISCOUNT_PCT = {
    'GOLD_HIGH':   20,
    'GOLD_LOW':    10,
    'SILVER_HIGH': 15,
    'SILVER_LOW':   5,
    'BRONZE_HIGH': 10,
    'BRONZE_LOW':   0,
    'ERROR':        0,
}

def get_discount_pct(tier_code):
    """Returns the discount percentage (int) for a given tier code."""
    return DISCOUNT_PCT.get(tier_code, 0)

def calculate_discount(belanja, member_tier):
    """
    Calculates discount tier based on:
    - belanja (purchase amount, valid range: 0 to 10,000,000)
    - member_tier (membership level: 0 = Bronze, 1 = Silver, 2 = Gold)
    
    Returns:
    - 'GOLD_HIGH' for Gold member with belanja >= 1,000,000 (20% discount)
    - 'GOLD_LOW' for Gold member with belanja < 1,000,000 (10% discount)
    - 'SILVER_HIGH' for Silver member with belanja >= 1,000,000 (15% discount)
    - 'SILVER_LOW' for Silver member with belanja < 1,000,000 (5% discount)
    - 'BRONZE_HIGH' for Bronze member with belanja >= 1,000,000 (10% discount)
    - 'BRONZE_LOW' for Bronze member with belanja < 1,000,000 (0% discount)
    - 'ERROR' for out of bounds, invalid formats, or non-numeric types
    """
    # Verify input types
    if isinstance(belanja, bool) or isinstance(member_tier, bool):
        return 'ERROR'
        
    if not isinstance(belanja, (int, float)):
        try:
            # Try to convert belanja to float
            belanja_val = float(belanja)
        except (ValueError, TypeError):
            return 'ERROR'
    else:
        belanja_val = float(belanja)
        
    if not isinstance(member_tier, int) or isinstance(member_tier, bool):
        try:
            # Try to convert member_tier to int
            # Reject floats (e.g. 1.5) by checking string representations
            if '.' in str(member_tier):
                return 'ERROR'
            member_tier_val = int(member_tier)
        except (ValueError, TypeError):
            return 'ERROR'
    else:
        member_tier_val = member_tier

    # Validate boundaries
    if belanja_val < 0 or belanja_val > 10000000:
        return 'ERROR'
    if member_tier_val not in [0, 1, 2]:
        return 'ERROR'

    # Nested decisions for discount determination
    if member_tier_val == 2: # Gold
        if belanja_val >= 1000000:
            return 'GOLD_HIGH'
        else:
            return 'GOLD_LOW'
            
    elif member_tier_val == 1: # Silver
        if belanja_val >= 1000000:
            return 'SILVER_HIGH'
        else:
            return 'SILVER_LOW'
            
    else: # Bronze (0)
        if belanja_val >= 1000000:
            return 'BRONZE_HIGH'
        else:
            return 'BRONZE_LOW'
