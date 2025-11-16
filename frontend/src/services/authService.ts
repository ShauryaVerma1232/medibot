import api from './api'

export async function login(credentials: any){
  return api.post('/auth/login', credentials)
}
