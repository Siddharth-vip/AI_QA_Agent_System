export const testData: Record<string, Record<string, string>> = {
  TC_LOGIN_001: {
    username: 'valid_username',
    password: 'valid_password',
    firstName: 'John',
    lastName: 'Doe',
    postalCode: '12345',
    productId: 'ABC123'
  },
  TC_LOGIN_002: {
    username: 'invalid_username',
    password: 'invalid_password',
    firstName: 'Jane',
    lastName: 'Doe',
    postalCode: '67890',
    productId: 'XYZ456'
  },
  TC_LOGIN_003: {
    username: '',
    password: '',
    firstName: 'John',
    lastName: 'Doe',
    postalCode: '12345',
    productId: 'ABC123'
  },
  TC_LOGIN_004: {
    username: 'valid_username',
    password: '',
    firstName: 'John',
    lastName: 'Doe',
    postalCode: '12345',
    productId: 'ABC123'
  },
  TC_LOGIN_005: {
    username: '',
    password: '',
    firstName: 'John',
    lastName: 'Doe',
    postalCode: '12345',
    productId: 'ABC123'
  },
  TC_LOGIN_006: {
    username: '',
    password: '',
    firstName: 'John',
    lastName: 'Doe',
    postalCode: '12345',
    productId: 'ABC123'
  }
};
