import React from 'react'
import Mark from '../logo.svg'

export default function Header(){
  return (
    <header className="site-header">
      <div className="brand">
        <img src={Mark} alt="Aether mark" className="mark" />
        <span className="wordmark">Aether</span>
      </div>
    </header>
  )
}
