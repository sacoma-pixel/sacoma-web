// RESTAURACION TOTAL de eGO al estado del 28/11/2026 (antes del rediseño).
// Pegar en la consola del navegador con el editor abierto (admin.egorealestate.com/WebSiteEditor/edit/9593).
// Deja VACIA la cabecera (headTags) de las 38 paginas originales y publica. Las paginas nuevas quedan sin enlazar.
(async()=>{
  const IDS=[2723078,2723081,2723082,2723083,2723086,2723087,2723088,2723089,2748181,2843350,2857789,2864262,2864263,2864264,2864265,2864266,2864267,2897895,2933189,2951334,2951335,2956340,2956341,2956342,2981617,3016229,3026372,3049160,3049862,3050517,3066860,3137682,3144841,3145582,3146082,3148910,3149200,3149898];
  let n=0; for(const id of IDS){const pg=_oWebSite.childs.find(c=>c.properties.id===id); if(pg&&(pg.properties.headTags||'')!==''){pg.properties.headTags='';n++}}
  Editor.hasChanges=true; const r=await Editor.save();
  Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'visible'});
  Editor.publish(true); return {paginasRestauradas:n,guardado:r&&r.message};
})()
