/* Pure state machine shared by UI and stress tests. */
(function(root){'use strict';
const work=Object.freeze(['lab','media','calc','library','audit','research']);
function transition(state,command){
  if(command==='return')command=state.last;
  if(work.includes(command))return {view:command,last:command};
  if(command==='guide'||command==='lesson')return {view:command,last:state.last};
  return state;
}
const api=Object.freeze({work,transition});if(typeof module==='object')module.exports=api;else root.FFNavigation=api;
})(globalThis);
