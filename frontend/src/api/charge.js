import request from './request.js'

export function listCharges(params) {
  return request.get('/charges', { params })
}

export function createCharge(data) {
  return request.post('/charges', data)
}
