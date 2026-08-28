import React from 'react'
import Header from './components/Header'

export default function App(){
  return (
    <div className="app">
      <Header />
      <main className="container">
        <section className="hero">
          <h1>Stop Learning<br/>What You Already Know.</h1>
          <p className="support">Aether understands where you want to go, what you already know, and builds the learning path that gets you there.</p>
          <div className="actions">
            <button className="btn primary">Set my goal</button>
            <button className="btn ghost">Start assessment</button>
          </div>
        </section>
      </main>
    </div>
  )
}
