import request from './request.js'

export function listCheckIns(params) {
  return request.get('/check-ins', { params })
}

export function createCheckIn(data) {
  return request.post('/check-ins', data)
}

export function checkout(id) {
  return request.post(`/check-ins/${id}/checkout`)
}
