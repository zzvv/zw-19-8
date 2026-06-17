import request from './request.js'

export function listTasks(params) {
  return request({
    url: '/cleaning-tasks',
    method: 'get',
    params
  })
}

export function getTask(id) {
  return request({
    url: `/cleaning-tasks/${id}`,
    method: 'get'
  })
}

export function createTask(data) {
  return request({
    url: '/cleaning-tasks',
    method: 'post',
    data
  })
}

export function assignTask(id, data) {
  return request({
    url: `/cleaning-tasks/${id}/assign`,
    method: 'post',
    data
  })
}

export function autoAssignTask(id) {
  return request({
    url: `/cleaning-tasks/${id}/auto-assign`,
    method: 'post'
  })
}

export function batchAutoAssign() {
  return request({
    url: '/cleaning-tasks/batch-auto-assign',
    method: 'post'
  })
}

export function startTask(id) {
  return request({
    url: `/cleaning-tasks/${id}/start`,
    method: 'post'
  })
}

export function completeTask(id, data) {
  return request({
    url: `/cleaning-tasks/${id}/complete`,
    method: 'post',
    data
  })
}

export function acceptTask(id, data) {
  return request({
    url: `/cleaning-tasks/${id}/accept`,
    method: 'post',
    data
  })
}

export function reassignTask(id, data) {
  return request({
    url: `/cleaning-tasks/${id}/reassign`,
    method: 'post',
    data
  })
}

export function deleteTask(id) {
  return request({
    url: `/cleaning-tasks/${id}`,
    method: 'delete'
  })
}

export function listHousekeepers() {
  return request({
    url: '/cleaning-tasks/housekeepers',
    method: 'get'
  })
}

export function getHousekeepersWorkload() {
  return request({
    url: '/cleaning-tasks/housekeepers/workload',
    method: 'get'
  })
}

export function autoCreateFromCheckout(checkInId) {
  return request({
    url: `/cleaning-tasks/auto-create-from-checkout/${checkInId}`,
    method: 'post'
  })
}
