import { CognitoUserPool, AuthenticationDetails, CognitoUser } from 'amazon-cognito-identity-js';

/**
 * Servicio de Autenticacion IDaaS con AWS Cognito (OAuth 2.0 / OpenID Connect).
 * Obtiene y gestiona tokens JWT firmados por el User Pool configurado en la nube.
 */
export const COGNITO_CONFIG = {
  UserPoolId: import.meta.env.VITE_COGNITO_USER_POOL_ID || 'us-east-1_4Rgib1wIK',
  ClientId: import.meta.env.VITE_COGNITO_CLIENT_ID || '24a5q70v6ns1tsqv3trttuv63g',
  Region: import.meta.env.VITE_COGNITO_REGION || 'us-east-1',
};

const userPool = new CognitoUserPool({
  UserPoolId: COGNITO_CONFIG.UserPoolId,
  ClientId: COGNITO_CONFIG.ClientId,
});

export function loginWithCognito(email, password) {
  return new Promise((resolve, reject) => {
    const authDetails = new AuthenticationDetails({
      Username: email,
      Password: password,
    });
    const cognitoUser = new CognitoUser({
      Username: email,
      Pool: userPool,
    });

    cognitoUser.authenticateUser(authDetails, {
      onSuccess: (result) => {
        const idToken = result.getIdToken().getJwtToken();
        const accessToken = result.getAccessToken().getJwtToken();
        resolve({
          idToken,
          accessToken,
          payload: decodeJwtPayload(idToken),
        });
      },
      onFailure: (err) => {
        reject(err);
      },
    });
  });
}

export function logoutFromCognito() {
  const currentUser = userPool.getCurrentUser();
  if (currentUser) {
    currentUser.signOut();
  }
}

export function decodeJwtPayload(token) {
  try {
    const base64Url = token.split('.')[1];
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );
    return JSON.parse(jsonPayload);
  } catch {
    return null;
  }
}
