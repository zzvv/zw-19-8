import request from './request.js'

export function listRoomTypes() {
  return request.get('/room-types')
}

export function createRoomType(data) {
  return request.post('/room-types', data)
}

export function updateRoomType(id, data) {
  return request.put(`/room-types/${id}`, data)
}

export function deleteRoomType(id) {
  return request.delete(`/room-types/${id}`)
}
