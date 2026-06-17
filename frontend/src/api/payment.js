import request from './request.js'

export function listPayments(params) {
  return request.get('/payments', { params })
}

export function createPayment(data) {
  return request.post('/payments', data)
}
