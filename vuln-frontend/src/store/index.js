import { createStore } from 'vuex'
import user from './modules/user'
import vuln from './modules/vuln'
import asset from './modules/asset'
import sub from './modules/sub'
import workorder from './modules/workorder'

export default createStore({
  modules: {
    user,
    vuln,
    asset,
    sub,
    workorder
  }
})