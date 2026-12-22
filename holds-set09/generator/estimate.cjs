const fs=require('node:fs'), path=require('node:path')
const CuraEngine=require('./engine.cjs')
async function slice(filename, mode, opts={}){
 if(!["solid","zones","zoneB","zoneC"].includes(mode)) throw new Error("Unrecognized analysis variant")
 let meta,log=[]
 const engine=await CuraEngine({noInitialRun:true,print:s=>log.push(s),printErr:s=>{if(process.env.TRACE)console.error(s.slice(0,120));log.push(s)}})
 const vol=engine.FS
 globalThis['cura-wasm-progress-callback']=()=>{}
 globalThis['cura-wasm-metadata-callback']=(...args)=>meta=args
 for (const file of ['fdmprinter','fdmextruder'])vol.writeFile(file+'.def.json',fs.readFileSync(path.resolve(__dirname,'node_modules/cura-wasm/src/definitions',file+'.def.json')))
 vol.writeFile('test.stl',fs.readFileSync(filename))
 const settings={meshfix_maximum_resolution:.4,meshfix_maximum_deviation:.04,meshfix_maximum_extrusion_area_deviation:50000,retraction_enable:false,machine_center_is_zero:true,machine_width:240,machine_depth:240,machine_height:130,material_diameter:1.75,layer_height:.20,layer_height_0:.20,adhesion_type:'none',support_enable:false,wall_line_count:8,wall_thickness:3.2,top_layers:7,bottom_layers:7,initial_bottom_layers:7,top_bottom_thickness:1.4,infill_pattern:'lines',infill_sparse_density:mode=='solid'?100:20,infill_line_distance:mode=='solid'?.4:2,infill_sparse_thickness:.2,infill_multiplier:1,center_object:false,mesh_position_x:0,mesh_position_y:0,mesh_position_z:0,...opts}
 const put=o=>Object.entries(o).flatMap(([k,v])=>['-s',k+'='+v])
 const args=['slice','-v','-j','fdmprinter.def.json','-o','study.gcode',...put(settings),'-l','test.stl']
 if(mode!=='solid'){
   vol.writeFile('pad.stl',fs.readFileSync(process.argv[4]))
   args.push('-l','pad.stl',...put({infill_mesh:true,infill_mesh_order:1,infill_pattern:'lines',infill_sparse_density:100,infill_line_distance:.4,wall_line_count:0,top_layers:0,bottom_layers:0,initial_bottom_layers:0}))
 }
 let res=engine.callMain(args)
 let code=vol.readFile('study.gcode',{encoding:'utf8'})
 let layer=(code.match(/;LAYER_COUNT:(\d+)/)||[])[1]
 if(!layer||!meta)throw new Error('No result '+log.slice(-8))
 return {res,mode,layer,meta,grams:meta[2]*.00107,size:code.length}
}
module.exports=slice
if(require.main===module)slice(process.argv[2],process.argv[3]).then(x=>console.log(JSON.stringify(x))).catch(e=>{console.error(String(e).slice(0,500));process.exit(1)})
