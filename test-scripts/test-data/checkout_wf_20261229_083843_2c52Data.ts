export const testData = {
  TC_CHECKOUT_001: {
    username: 'valid_username',
    password: 'valid_password',
  },
  TC_CHECKOUT_002: {
    username: 'invalid_username',
    password: 'invalid_password',
  },
  TC_CHECKOUT_003: {
    username: 'valid_username',
    password: '',
  },
  TC_CHECKOUT_004: {
    username: '',
    password: 'invalid_password',
  },
  TC_CHECKOUT_005: {
    firstName: '',
    lastName: '',
    postalCode: '',
  },
  TC_CHECKOUT_006: {
    firstName: 'valid_first_name',
    lastName: 'valid_last_name',
    postalCode: 'valid_postal_code',
  },
  TC_CHECKOUT_007: {
    username: 'invalid_username',
    password: 'invalid_password',
  },
} as const;
