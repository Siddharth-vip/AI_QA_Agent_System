export const testData = {
  TC_LOGIN_001: {
    username: 'ValidUsername',
    password: 'ValidPassword',
  },
  TC_LOGIN_002: {
    username: 'InvalidUsername',
    password: 'InvalidPassword',
  },
  TC_LOGIN_003: {
    username: 'ValidUsernameWithSpecialChars',
    password: 'ValidPasswordWithSpecialChars',
  },
  TC_LOGIN_004: {
    username: 'InvalidUsernameWithSpecialChars',
    password: 'InvalidPasswordWithSpecialChars',
  },
  TC_CHECKOUT_001: {
    firstName: 'ValidFirstName',
    lastName: 'ValidLastName',
    postalCode: 'ValidPostalCode',
  },
  TC_CHECKOUT_002: {
    firstName: 'InvalidFirstName',
    lastName: 'InvalidLastName',
    postalCode: 'InvalidPostalCode',
  },
  TC_CART_001: {
    productId: 'ProductID',
  },
  TC_CART_002: {
    productId: 'ProductIDToRemove',
  },
} as const;
