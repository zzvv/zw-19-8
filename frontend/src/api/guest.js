import request from './request.js'

export function listGuests(params) {
  return request.get('/guests', { params })
}

export function createGuest(data) {
  return request.post('/guests', data)
}

export function updateGuest(id, data) {
  return request.put(`/guests/${id}`, data)
}

export function deleteGuest(id) {
  return request.delete(`/guests/${id}`)
}
