import random
import string

def generate_crypto_address(coin):
    if coin == 'BTC':
        return '1' + ''.join(random.choices(string.ascii_letters + string.digits, k=33))
    elif coin == 'ETH':
        return '0x' + ''.join(random.choices(string.hexdigits.lower(), k=40))
    elif coin == 'LTC':
        return 'L' + ''.join(random.choices(string.ascii_letters + string.digits, k=33))
    else:
        return None