import request from './request.js'

export function listRooms(params) {
  return request.get('/rooms', { params })
}

export function createRoom(data) {
  return request.post('/rooms', data)
}

export function updateRoom(id, data) {
  return request.put(`/rooms/${id}`, data)
}

export function updateRoomStatus(id, status) {
  return request.post(`/rooms/${id}/status`, null, { params: { status } })
}

export function deleteRoom(id) {
  return request.delete(`/rooms/${id}`)
}
