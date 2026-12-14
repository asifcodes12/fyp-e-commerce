// Middleware: unknown routes and errors -> clean JSON (no stack traces to customers).
function notFound(req,res){res.status(404).json({message:'Route not found.'})}
function errorHandler(err,req,res,next){
  const status=err.statusCode||500;
  let message=err.message||'Something went wrong.';
  if(/buffering timed out|ECONNREFUSED|MongoServerSelection/.test(message))
    message='Database is not connected. Please check MONGO_URI and make sure MongoDB is running.';
  if(status>=500) console.error(err.message);
  res.status(status).json({message});
}
module.exports={notFound,errorHandler};
