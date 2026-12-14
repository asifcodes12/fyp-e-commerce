// Page: Login/Register — real backend auth, clear error if backend is offline.
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { login, register, logout, currentUser } from '../services/authService.js';
export default function Auth({mode}){
  const [form,setForm]=useState({name:'',email:'',password:''}); const [error,setError]=useState(''); const navigate=useNavigate();
  const user=currentUser();
  async function submit(e){e.preventDefault();try{const u=mode==='register'?await register(form):await login(form);navigate(u.role==='admin'?'/admin':'/shop')}catch(err){setError(err.response?.data?.message||'Could not connect to the server. Please make sure the backend and database are running.')}}
  if(user) return <section className="section page"><div className="panel glass center"><h1>Welcome, {user.name}</h1><p>{user.email} · {user.role}</p>
    {user.role==='admin'&&<Link className="btn primary" to="/admin">Open Admin Panel</Link>}{' '}
    <button className="btn ghost" onClick={()=>{logout();navigate('/')}}>Logout</button></div></section>;
  return <section className="section page narrow"><form className="panel glass form" onSubmit={submit}>
    <h1 className="page-title">{mode==='register'?'Create Account':'Login'}</h1>
    {mode==='register'&&<label>Name<input value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/></label>}
    <label>Email<input type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/></label>
    <label>Password<input type="password" value={form.password} onChange={e=>setForm({...form,password:e.target.value})}/></label>
    {error&&<p className="error">{error}</p>}<button className="btn primary block">{mode==='register'?'Register':'Login'}</button>
    <p className="center">{mode==='register'?<>Already have an account? <Link to="/login">Login</Link></>:<>New here? <Link to="/register">Create account</Link></>}</p>
  </form></section>;
}
