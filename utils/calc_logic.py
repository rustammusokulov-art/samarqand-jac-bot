# Official Bank Interest Rates Schedule & Fixed Model Rates for Samarqand JAC Motors

FIXED_24_9_MODELS = {'t9', 't8', 'rf8', 'm4_plus', 'sunray_van', 'm3_van'}

BANK_RATES = {
    'ofb': {
        'name': 'Orient Finance Bank (OFB)',
        'rates': {
            30: {12: 13.5, 18: 17.0, 24: 19.0, 36: 21.0, 48: 22.0, 60: 22.5},
            40: {12: 10.5, 18: 14.5, 24: 17.0, 36: 19.5, 48: 20.5, 60: 21.0},
            50: {12: 6.5, 18: 12.0, 24: 14.5, 36: 17.5, 48: 18.5, 60: 19.5},
            60: {12: 2.5, 18: 10.0, 24: 12.5, 36: 16.0, 48: 17.5, 60: 18.5},
            70: {12: 0.0, 18: 4.5, 24: 9.0, 36: 13.5, 48: 15.5, 60: 17.0},
        }
    },
    'apex': {
        'name': 'ApexBank',
        'rates': {
            25: {6: 4.0, 12: 15.0, 18: 19.0, 24: 21.0, 36: 23.0, 48: 25.0},
            30: {6: 2.0, 12: 14.0, 18: 18.0, 24: 20.0, 36: 22.0, 48: 24.0},
            40: {6: 0.0, 12: 11.5, 18: 16.5, 24: 19.0, 36: 21.0, 48: 23.0},
            50: {6: 0.0, 12: 8.0, 18: 14.0, 24: 17.0, 36: 20.0, 48: 22.0},
            60: {6: 0.0, 12: 2.5, 18: 10.0, 24: 14.0, 36: 18.0, 48: 20.0},
        }
    },
    'kapital': {
        'name': 'Kapitalbank',
        'rates': {
            25: {12: 10.76, 24: 16.8, 36: 18.92, 48: 19.99, 60: 20.63},
            30: {12: 9.76, 24: 16.27, 36: 18.55, 48: 19.70, 60: 20.39},
            40: {12: 7.33, 24: 14.95, 36: 17.62, 48: 18.97, 60: 19.77},
            50: {12: 2.95, 24: 12.14, 36: 15.36, 48: 16.99, 60: 17.96},
            60: {12: 0.0, 24: 9.31, 36: 13.37, 48: 15.43, 60: 16.66},
            70: {12: 0.0, 24: 4.50, 36: 9.99, 48: 12.77, 60: 14.44},
        }
    },
    'sqb': {
        'name': 'SQB (Sanoat Qurilish Bank)',
        'rates': {
            25: {6: 2.0, 10: 13.0, 12: 15.0, 24: 22.0, 36: 24.0, 48: 24.5},
            35: {6: 0.0, 10: 11.0, 12: 14.0, 24: 21.0, 36: 23.0, 48: 24.0},
            50: {6: 0.0, 10: 6.0, 12: 10.0, 24: 19.0, 36: 23.0, 48: 23.0},
            60: {6: 0.0, 10: 0.0, 12: 5.0, 24: 17.0, 36: 21.0, 48: 22.0},
        }
    },
    'hamkor_official': {
        'name': 'Hamkorbank (Расмий даромад)',
        'rates': {
            25: {12: 11.0, 15: 15.0, 18: 17.0, 20: 17.5, 22: 18.5, 24: 19.0},
            30: {12: 10.0, 15: 14.5, 18: 16.0, 20: 17.0, 22: 17.5, 24: 18.5},
            40: {12: 7.5, 15: 12.4, 18: 14.5, 20: 15.5, 22: 16.5, 24: 17.0},
        }
    },
    'hamkor_unofficial': {
        'name': 'Hamkorbank (Норасмий даромад)',
        'rates': {
            30: {12: 14.0, 15: 16.5, 18: 18.0, 20: 19.0, 22: 19.5, 24: 20.5},
            40: {12: 11.5, 15: 14.5, 18: 16.5, 20: 17.5, 22: 18.5, 24: 19.0},
            50: {12: 8.0, 15: 11.5, 18: 14.0, 20: 15.0, 22: 16.0, 24: 17.0},
            60: {12: 2.5, 15: 7.0, 18: 10.5, 20: 12.0, 22: 13.0, 24: 14.0},
        }
    }
}

def calculate_bank_loan(car_id: str, price_uzs: int, bank_key: str, down_pct: int, term_months: int) -> dict:
    """
    Calculates monthly loan payments.
    For T9, T8, RF8, M4, Sunray Van, and M3 Van -> fixed 24.9% rate.
    For other models -> standard bank rate schedule.
    """
    if car_id in FIXED_24_9_MODELS:
        annual_rate_pct = 24.9
        bank_name = "Автокредит (24.9% ставка)"
        down_amount = int(price_uzs * (down_pct / 100.0))
        loan_amount = price_uzs - down_amount
        monthly_rate = (annual_rate_pct / 100.0) / 12.0
        monthly_payment = int(loan_amount * (monthly_rate * (1 + monthly_rate) ** term_months) / ((1 + monthly_rate) ** term_months - 1))
        return {
            'is_fixed': True,
            'bank_name': bank_name,
            'price': price_uzs,
            'down_pct': down_pct,
            'down_amount': down_amount,
            'loan_amount': loan_amount,
            'term': term_months,
            'annual_rate': annual_rate_pct,
            'monthly_pay': monthly_payment
        }

    bank_info = BANK_RATES.get(bank_key, BANK_RATES['ofb'])
    bank_name = bank_info['name']
    rates_dict = bank_info['rates']
    
    # Find matching down payment rate or fallback
    available_downs = sorted(rates_dict.keys())
    closest_down = available_downs[0]
    for d in available_downs:
        if down_pct >= d:
            closest_down = d
            
    term_dict = rates_dict[closest_down]
    available_terms = sorted(term_dict.keys())
    closest_term = available_terms[0]
    for t in available_terms:
        if term_months >= t:
            closest_term = t
            
    annual_rate_pct = term_dict[closest_term]
    
    down_amount = int(price_uzs * (closest_down / 100.0))
    loan_amount = price_uzs - down_amount
    
    if annual_rate_pct == 0:
        monthly_payment = int(loan_amount / max(closest_term, 1))
    else:
        monthly_rate = (annual_rate_pct / 100.0) / 12.0
        monthly_payment = int(loan_amount * (monthly_rate * (1 + monthly_rate) ** closest_term) / ((1 + monthly_rate) ** closest_term - 1))
        
    return {
        'is_fixed': False,
        'bank_name': bank_name,
        'price': price_uzs,
        'down_pct': closest_down,
        'down_amount': down_amount,
        'loan_amount': loan_amount,
        'term': closest_term,
        'annual_rate': annual_rate_pct,
        'monthly_pay': monthly_payment
    }
