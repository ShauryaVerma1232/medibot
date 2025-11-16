import api from './api'

export async function sendMessage(payload: any){
  return api.post('/chat/message', payload)
}
