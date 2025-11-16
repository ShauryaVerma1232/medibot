export default function useEncryption(){
  return { encrypt: (s:string)=>s, decrypt:(s:string)=>s }
}
