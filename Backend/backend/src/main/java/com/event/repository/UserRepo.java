package com.event.repository;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.event.entity.Users;

@Repository
public interface UserRepo extends JpaRepository<Users,Integer> {

    Users findByEmail(String username);
    
    Optional<Users> findById(Long id);

}
