import request from './request.js'

export function listReservations(params) {
  return request.get('/reservations', { params })
}

export function createReservation(data) {
  return request.post('/reservations', data)
}

export function confirmReservation(id) {
  return request.post(`/reservations/${id}/confirm`)
}

export function cancelReservation(id) {
  return request.post(`/reservations/${id}/cancel`)
}
